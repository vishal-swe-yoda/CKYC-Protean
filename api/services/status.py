from api.models.ckyc import RequestType, WorkflowStatus
from api.models.requests import ProbableMatchAction
from api.models.responses import StatusResponse, WorkflowResponse
from api.services import idempotency


def get(request_id: str, correlation_id: str) -> StatusResponse:
    return StatusResponse(
        requestId=request_id,
        requestType=RequestType.create,
        status=WorkflowStatus.pending,
        proteanStatus="PENDING",
    )


def probable_match_action(
    request_id: str,
    payload: ProbableMatchAction,
    correlation_id: str,
    idempotency_key: str,
) -> WorkflowResponse:
    re_id = request_id[:10]
    cached = idempotency.replay(re_id, idempotency_key, payload)
    if cached:
        return WorkflowResponse(**cached)
    response = WorkflowResponse(
        requestId=request_id,
        requestType=RequestType.create,
        status=WorkflowStatus.submitted,
        message=f"Probable match action {payload.decision} submitted",
    )
    idempotency.store(re_id, idempotency_key, payload, response.model_dump(mode="json"))
    return response
