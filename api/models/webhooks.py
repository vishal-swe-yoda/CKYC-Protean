from pydantic import BaseModel, HttpUrl


class WebhookDelivery(BaseModel):
    eventId: str
    event: str
    url: HttpUrl
    status: str
