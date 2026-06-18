from fastapi import APIRouter, Header, status

from api.models.requests import CreateRequest
from api.models.responses import WorkflowResponse
from api.services import create as createService

router = APIRouter(prefix="/v1/ckyc", tags=["create"])


@router.post("/creates", response_model=WorkflowResponse, status_code=status.HTTP_202_ACCEPTED)
def create(
    payload: CreateRequest,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
    x_idempotency_key: str = Header(..., alias="x-idempotency-key"),
) -> WorkflowResponse:
    return createService.run(payload, x_correlation_id, x_idempotency_key)
