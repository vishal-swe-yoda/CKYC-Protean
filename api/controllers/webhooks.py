from fastapi import APIRouter, Header, status

from api.models.requests import WebhookSubscription
from api.models.responses import WebhookSubscriptionResponse
from api.services import webhooks as webhooksService

router = APIRouter(prefix="/v1/webhooks", tags=["webhooks"])


@router.post(
    "/subscriptions",
    response_model=WebhookSubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def subscribe(
    payload: WebhookSubscription,
    x_correlation_id: str = Header(..., alias="x-correlation-id"),
    x_idempotency_key: str = Header(..., alias="x-idempotency-key"),
) -> WebhookSubscriptionResponse:
    return webhooksService.subscribe(payload, x_correlation_id, x_idempotency_key)
