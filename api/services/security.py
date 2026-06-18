import json
from collections.abc import Awaitable, Callable
from ipaddress import ip_address, ip_network
from typing import Any

from fastapi import Request, Response, status
from pydantic_settings import BaseSettings, SettingsConfigDict
from starlette.middleware.base import BaseHTTPMiddleware

from api.services import audit
from api.services.redaction import redact


class SecuritySettings(BaseSettings):
    ckyc_allowed_client_ips: str = ""
    ckyc_trust_proxy_headers: bool = False
    ckyc_audit_hash_secret: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_networks(self):
        return [
            ip_network(item.strip(), strict=False)
            for item in self.ckyc_allowed_client_ips.split(",")
            if item.strip()
        ]


class IpAllowlistMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, settings: SecuritySettings | None = None) -> None:
        super().__init__(app)
        self.settings = settings or SecuritySettings()

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]):
        networks = self.settings.allowed_networks
        if not networks:
            return await call_next(request)

        client_ip = _client_ip(request, self.settings.ckyc_trust_proxy_headers)
        if not _is_allowed_ip(client_ip, networks):
            return Response(status_code=status.HTTP_403_FORBIDDEN, content="IP not allowed")

        return await call_next(request)


class AuditMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, settings: SecuritySettings | None = None) -> None:
        super().__init__(app)
        self.settings = settings or SecuritySettings()

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]):
        body = await request.body()
        request._receive = _receive_body(body)

        response = await call_next(request)

        metadata = {
            "query": dict(request.query_params),
            "headers": _safe_headers(request),
            "body": _json_body(body),
            "clientIp": _client_ip(request, self.settings.ckyc_trust_proxy_headers),
        }
        audit.record_secure(
            re_id=_re_id(metadata["body"]),
            request_id=response.headers.get("x-request-id"),
            correlation_id=request.headers.get("x-correlation-id"),
            method=request.method,
            endpoint=request.url.path,
            status="SUCCESS" if response.status_code < 400 else "FAILED",
            http_status=response.status_code,
            metadata=metadata,
            secret=self.settings.ckyc_audit_hash_secret,
        )
        return response


def _client_ip(request: Request, trust_proxy_headers: bool) -> str | None:
    if trust_proxy_headers:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else None


def _is_allowed_ip(client_ip: str | None, networks) -> bool:
    if not client_ip:
        return False
    try:
        parsed_ip = ip_address(client_ip)
    except ValueError:
        return False
    return any(parsed_ip in network for network in networks)


def _receive_body(body: bytes):
    async def receive() -> dict[str, Any]:
        return {"type": "http.request", "body": body, "more_body": False}

    return receive


def _json_body(body: bytes) -> Any:
    if not body:
        return {}
    try:
        return redact(json.loads(body))
    except json.JSONDecodeError:
        return "[NON_JSON_BODY]"


def _safe_headers(request: Request) -> dict[str, str]:
    return redact(
        {
            key: value
            for key, value in request.headers.items()
            if key.lower() in {"authorization", "content-type", "x-correlation-id", "x-idempotency-key"}
        }
    )


def _re_id(body: Any) -> str | None:
    if isinstance(body, dict):
        value = body.get("reId")
        return value if isinstance(value, str) else None
    return None
