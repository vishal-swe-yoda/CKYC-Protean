from api.models.ckyc import RequestType
from api.models.requests import DownloadRequest
from api.models.responses import WorkflowResponse
from api.services import audit, idempotency


def run(payload: DownloadRequest, correlation_id: str, idempotency_key: str) -> WorkflowResponse:
    cached = idempotency.replay(payload.reId, idempotency_key, payload)
    if cached:
        return WorkflowResponse(**cached)
    response = WorkflowResponse(
        requestType=RequestType.download,
        message="Download workflow submitted",
    )
    idempotency.store(payload.reId, idempotency_key, payload, response.model_dump(mode="json"))
    audit.record(payload.reId, response.requestId, correlation_id, "/v1/ckyc/downloads", "PENDING")
    return response
