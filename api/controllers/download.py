from fastapi import APIRouter, Header, status

from api.models.requests import DownloadRequest
from api.models.responses import WorkflowResponse
from api.services import download as downloadService

router = APIRouter(prefix="/v1/ckyc", tags=["download"])


@router.post("/downloads", response_model=WorkflowResponse, status_code=status.HTTP_202_ACCEPTED)
def download(
    payload: DownloadRequest,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
    x_idempotency_key: str = Header(..., alias="x-idempotency-key"),
) -> WorkflowResponse:
    return downloadService.run(payload, x_correlation_id, x_idempotency_key)
