from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_search_requires_correlation_id() -> None:
    response = client.post(
        "/v1/ckyc/search",
        json={"reId": "RE001", "entityType": "INDIVIDUAL", "searchKey": "S1"},
    )

    assert response.status_code == 422


def test_search_returns_completed_response() -> None:
    response = client.post(
        "/v1/ckyc/search",
        headers={"x-correlation-id": "corr-1"},
        json={"reId": "RE001", "entityType": "INDIVIDUAL", "searchKey": "S1"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["searchKey"] == "S1"
