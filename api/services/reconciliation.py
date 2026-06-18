from datetime import date

from api.models.responses import ReconciliationResponse


def fetch(from_date: date, to_date: date, correlation_id: str) -> ReconciliationResponse:
    return ReconciliationResponse(fromDate=from_date, toDate=to_date)
