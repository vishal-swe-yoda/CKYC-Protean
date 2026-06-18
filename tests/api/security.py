from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.main import app
from api.services import audit
from api.services.security import IpAllowlistMiddleware, SecuritySettings


def test_audit_middleware_redacts_pii() -> None:
    audit.reset_secure_events()
    client = TestClient(app)

    client.post(
        "/v1/ckyc/search",
        headers={"x-correlation-id": "corr-1", "authorization": "Bearer secret-token"},
        json={
            "reId": "RE001",
            "entityType": "INDIVIDUAL",
            "searchKey": "S1",
            "identifiers": {"pan": "ABCDE1234F", "photo": "A" * 300},
        },
    )

    event = audit.secure_events[-1]
    assert event["correlationId"] == "corr-1"
    assert event["reId"] == "RE001"
    assert event["metadata"]["headers"]["authorization"] == "[REDACTED]"
    assert event["metadata"]["body"]["identifiers"]["pan"] == "[REDACTED]"
    assert event["metadata"]["body"]["identifiers"]["photo"] == "[REDACTED]"


def test_ip_allowlist_blocks_unregistered_client_ip() -> None:
    protected = FastAPI()
    protected.add_middleware(
        IpAllowlistMiddleware,
        settings=SecuritySettings(ckyc_allowed_client_ips="203.0.113.10"),
    )

    @protected.get("/protected")
    def endpoint() -> dict[str, str]:
        return {"status": "ok"}

    response = TestClient(protected).get("/protected")

    assert response.status_code == 403
