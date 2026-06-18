from api.models.requests import SearchRequest
from api.models.responses import SearchResponse
from api.services import audit


def run(payload: SearchRequest, correlation_id: str) -> SearchResponse:
    response = SearchResponse(searchKey=payload.searchKey)
    audit.record(payload.reId, response.requestId, correlation_id, "/v1/ckyc/search", "SUCCESS")
    return response
