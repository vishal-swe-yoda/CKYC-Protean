from fastapi import APIRouter, Header, status

from api.models.requests import UpdateRequest
from api.models.responses import WorkflowResponse
from api.services import update as updateService

router = APIRouter(prefix="/v1/ckyc", tags=["update"])


@router.post("/updates", response_model=WorkflowResponse, status_code=status.HTTP_202_ACCEPTED)
def update(
    payload: UpdateRequest,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
    x_idempotency_key: str = Header(..., alias="x-idempotency-key"),
) -> WorkflowResponse:
    return updateService.run(payload, x_correlation_id, x_idempotency_key)
