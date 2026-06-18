from datetime import date

from fastapi import APIRouter, Header, Query

from api.models.responses import ReconciliationResponse
from api.services import reconciliation as reconciliationService

router = APIRouter(prefix="/v1/reconciliation", tags=["reconciliation"])


@router.get("/updates", response_model=ReconciliationResponse)
def updates(
    fromDate: date = Query(...),
    toDate: date = Query(...),
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
) -> ReconciliationResponse:
    return reconciliationService.fetch(fromDate, toDate, x_correlation_id)
