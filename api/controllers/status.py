from fastapi import APIRouter, Header, status

from api.models.requests import ProbableMatchAction
from api.models.responses import StatusResponse, WorkflowResponse
from api.services import status as statusService

router = APIRouter(prefix="/v1/ckyc", tags=["status"])


@router.get("/requests/{requestId}", response_model=StatusResponse)
def request_status(
    requestId: str,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
) -> StatusResponse:
    return statusService.get(requestId, x_correlation_id)


@router.post(
    "/probableMatches/{requestId}/actions",
    response_model=WorkflowResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def probable_match_action(
    requestId: str,
    payload: ProbableMatchAction,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
    x_idempotency_key: str = Header(..., alias="x-idempotency-key"),
) -> WorkflowResponse:
    return statusService.probable_match_action(
        requestId, payload, x_correlation_id, x_idempotency_key
    )
