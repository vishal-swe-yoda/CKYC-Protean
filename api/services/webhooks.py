from api.models.requests import WebhookSubscription
from api.models.responses import WebhookSubscriptionResponse


def subscribe(
    payload: WebhookSubscription, correlation_id: str, idempotency_key: str
) -> WebhookSubscriptionResponse:
    return WebhookSubscriptionResponse(events=payload.events, active=payload.active)
