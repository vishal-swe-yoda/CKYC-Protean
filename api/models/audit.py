from datetime import datetime, timezone

from pydantic import BaseModel


class AuditEvent(BaseModel):
    reId: str
    requestId: str
    correlationId: str
    endpoint: str
    status: str
    createdAt: datetime = datetime.now(timezone.utc)
