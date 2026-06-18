from datetime import date, datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

from api.models.ckyc import RequestType, WorkflowStatus


def new_request_id() -> str:
    return f"req_{uuid4().hex[:24]}"


class SearchResponse(BaseModel):
    requestId: str = Field(default_factory=new_request_id)
    status: WorkflowStatus = WorkflowStatus.completed
    searchKey: str
    matches: list[dict[str, Any]] = Field(default_factory=list)


class WorkflowResponse(BaseModel):
    requestId: str = Field(default_factory=new_request_id)
    requestType: RequestType
    status: WorkflowStatus = WorkflowStatus.submitted
    message: str


class StatusResponse(BaseModel):
    requestId: str
    requestType: RequestType
    status: WorkflowStatus
    consentStatus: str | None = None
    proteanStatus: str | None = None
    lastError: str | None = None
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ReconciliationResponse(BaseModel):
    batchId: str = Field(default_factory=lambda: f"batch_{uuid4().hex[:20]}")
    fromDate: date
    toDate: date
    status: WorkflowStatus = WorkflowStatus.completed
    records: list[dict[str, Any]] = Field(default_factory=list)


class WebhookSubscriptionResponse(BaseModel):
    subscriptionId: str = Field(default_factory=lambda: f"wh_{uuid4().hex[:20]}")
    events: list[str]
    active: bool
