from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urljoin

import httpx
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProteanSettings(BaseSettings):
    ckyc_protean_base_url: str = "https://sandbox-protean.example.invalid"
    ckyc_protean_token_path: str = "/oauth/token"
    ckyc_protean_search_path: str = "/ckyc/search"
    ckyc_protean_download_path: str = "/ckyc/download"
    ckyc_protean_create_path: str = "/ckyc/create"
    ckyc_protean_update_path: str = "/ckyc/update"
    ckyc_protean_status_path: str = "/ckyc/status"
    ckyc_protean_client_id: str = ""
    ckyc_protean_client_secret: str = ""
    ckyc_mtls_client_key_path: str | None = None
    ckyc_mtls_client_cert_path: str | None = None
    ckyc_mtls_root_cert_path: str | None = None
    timeout_seconds: float = Field(default=30.0, gt=0)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class ProteanApiError(RuntimeError):
    def __init__(self, status_code: int, message: str, body: Any | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class ProteanClient:
    def __init__(
        self,
        settings: ProteanSettings | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.settings = settings or ProteanSettings()
        self._token: str | None = None
        self._token_expires_at = datetime.min.replace(tzinfo=timezone.utc)
        self._owns_client = http_client is None
        self.http = http_client or self._build_http_client()

    def close(self) -> None:
        if self._owns_client:
            self.http.close()

    def _build_http_client(self) -> httpx.Client:
        kwargs: dict[str, Any] = {
            "timeout": self.settings.timeout_seconds,
        }
        cert = self._client_cert()
        if cert:
            kwargs["cert"] = cert
        if self.settings.ckyc_mtls_root_cert_path:
            kwargs["verify"] = self.settings.ckyc_mtls_root_cert_path
        return httpx.Client(**kwargs)

    def _client_cert(self) -> tuple[str, str] | None:
        cert_path = self.settings.ckyc_mtls_client_cert_path
        key_path = self.settings.ckyc_mtls_client_key_path
        if cert_path and key_path:
            return cert_path, key_path
        return None

    def _url(self, path: str) -> str:
        if path.startswith(("http://", "https://")):
            return path
        return urljoin(f"{self.settings.ckyc_protean_base_url.rstrip('/')}/", path.lstrip("/"))

    def get_token(self) -> str:
        if self._token and datetime.now(timezone.utc) < self._token_expires_at:
            return self._token

        response = self.http.post(
            self._url(self.settings.ckyc_protean_token_path),
            data={
                "grant_type": "client_credentials",
                "client_id": self.settings.ckyc_protean_client_id,
                "client_secret": self.settings.ckyc_protean_client_secret,
            },
            headers={"content-type": "application/x-www-form-urlencoded"},
        )
        body = self._decode(response)
        access_token = body.get("access_token")
        if not access_token:
            raise ProteanApiError(response.status_code, "Protean token response missing access_token", body)

        expires_in = int(body.get("expires_in", 300))
        self._token = access_token
        self._token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=max(expires_in - 30, 1))
        return access_token

    def search(self, payload: dict[str, Any], correlation_id: str) -> dict[str, Any]:
        return self.post(self.settings.ckyc_protean_search_path, payload, correlation_id)

    def download(
        self, payload: dict[str, Any], correlation_id: str, idempotency_key: str
    ) -> dict[str, Any]:
        return self.post(
            self.settings.ckyc_protean_download_path, payload, correlation_id, idempotency_key
        )

    def create(
        self, payload: dict[str, Any], correlation_id: str, idempotency_key: str
    ) -> dict[str, Any]:
        return self.post(self.settings.ckyc_protean_create_path, payload, correlation_id, idempotency_key)

    def update(
        self, payload: dict[str, Any], correlation_id: str, idempotency_key: str
    ) -> dict[str, Any]:
        return self.post(self.settings.ckyc_protean_update_path, payload, correlation_id, idempotency_key)

    def status(self, payload: dict[str, Any], correlation_id: str) -> dict[str, Any]:
        return self.post(self.settings.ckyc_protean_status_path, payload, correlation_id)

    def post(
        self,
        path: str,
        payload: dict[str, Any],
        correlation_id: str,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        headers = {
            "authorization": f"Bearer {self.get_token()}",
            "x-correlation-id": correlation_id,
        }
        if idempotency_key:
            headers["x-idempotency-key"] = idempotency_key

        response = self.http.post(self._url(path), json=payload, headers=headers)
        return self._decode(response)

    def _decode(self, response: httpx.Response) -> dict[str, Any]:
        try:
            body = response.json()
        except ValueError:
            body = {"raw": response.text}

        if response.is_error:
            message = body.get("message") or body.get("error") or "Protean API request failed"
            raise ProteanApiError(response.status_code, message, body)

        if not isinstance(body, dict):
            raise ProteanApiError(response.status_code, "Protean response must be a JSON object", body)

        return body
