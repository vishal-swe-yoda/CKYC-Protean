from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_create_requires_idempotency_key() -> None:
    response = client.post(
        "/v1/ckyc/creates",
        headers={"x-correlation-id": "corr-1"},
        json={
            "reId": "RE001",
            "entityType": "INDIVIDUAL",
            "customerRef": "C1",
            "payload": {"name": "Example"},
        },
    )

    assert response.status_code == 422


def test_create_returns_accepted() -> None:
    response = client.post(
        "/v1/ckyc/creates",
        headers={"x-correlation-id": "corr-1", "x-idempotency-key": "idem-1"},
        json={
            "reId": "RE001",
            "entityType": "INDIVIDUAL",
            "customerRef": "C1",
            "payload": {"name": "Example"},
        },
    )

    assert response.status_code == 202
    assert response.json()["requestType"] == "CREATE"
