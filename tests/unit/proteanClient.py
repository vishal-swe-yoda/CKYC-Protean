import httpx
import pytest

from api.services.proteanClient import ProteanApiError, ProteanClient, ProteanSettings


def settings() -> ProteanSettings:
    return ProteanSettings(
        ckyc_protean_base_url="https://protean.test",
        ckyc_protean_client_id="client-id",
        ckyc_protean_client_secret="client-secret",
        ckyc_mtls_client_cert_path="client.crt",
        ckyc_mtls_client_key_path="client.key",
        ckyc_mtls_root_cert_path="root.crt",
    )


def test_client_cert_uses_cert_and_key_paths() -> None:
    client = ProteanClient(settings=settings(), http_client=httpx.Client())

    assert client._client_cert() == ("client.crt", "client.key")


def test_get_token_caches_token() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert request.url.path == "/oauth/token"
        return httpx.Response(200, json={"access_token": "token-1", "expires_in": 300})

    client = ProteanClient(settings=settings(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    assert client.get_token() == "token-1"
    assert client.get_token() == "token-1"
    assert calls == 1


def test_post_sends_bearer_correlation_and_idempotency_headers() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.url.path == "/oauth/token":
            return httpx.Response(200, json={"access_token": "token-1", "expires_in": 300})
        assert request.headers["authorization"] == "Bearer token-1"
        assert request.headers["x-correlation-id"] == "corr-1"
        assert request.headers["x-idempotency-key"] == "idem-1"
        return httpx.Response(200, json={"status": "ACCEPTED"})

    client = ProteanClient(settings=settings(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    response = client.create({"field": "value"}, "corr-1", "idem-1")

    assert response == {"status": "ACCEPTED"}
    assert [request.url.path for request in seen] == ["/oauth/token", "/ckyc/create"]


def test_error_response_raises_protean_api_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/oauth/token":
            return httpx.Response(200, json={"access_token": "token-1", "expires_in": 300})
        return httpx.Response(400, json={"error": "VALIDATION_ERROR"})

    client = ProteanClient(settings=settings(), http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    with pytest.raises(ProteanApiError) as error:
        client.search({"bad": "payload"}, "corr-1")

    assert error.value.status_code == 400
    assert error.value.body == {"error": "VALIDATION_ERROR"}
