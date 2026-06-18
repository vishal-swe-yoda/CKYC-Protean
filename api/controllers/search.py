from fastapi import APIRouter, Header

from api.models.requests import SearchRequest
from api.models.responses import SearchResponse
from api.services import search as searchService

router = APIRouter(prefix="/v1/ckyc", tags=["search"])


@router.post("/search", response_model=SearchResponse)
def search(
    payload: SearchRequest,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
) -> SearchResponse:
    return searchService.run(payload, x_correlation_id)
