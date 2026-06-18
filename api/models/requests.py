from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl

from api.models.ckyc import EntityType


class SearchRequest(BaseModel):
    reId: str = Field(min_length=1, max_length=10)
    entityType: EntityType
    searchKey: str = Field(min_length=1, max_length=50)
    identifiers: dict[str, Any] = Field(default_factory=dict)


class DownloadRequest(BaseModel):
    reId: str = Field(min_length=1, max_length=10)
    ckycNo: str = Field(min_length=1, max_length=14)
    consentRef: str = Field(min_length=1, max_length=100)


class CreateRequest(BaseModel):
    reId: str = Field(min_length=1, max_length=10)
    entityType: EntityType
    customerRef: str = Field(min_length=1, max_length=50)
    payload: dict[str, Any]


class UpdateRequest(BaseModel):
    reId: str = Field(min_length=1, max_length=10)
    ckycNo: str = Field(min_length=1, max_length=14)
    payload: dict[str, Any]


class ProbableMatchAction(BaseModel):
    decision: Literal["MATCH", "NO_MATCH"]
    reason: str = Field(min_length=1, max_length=250)
    decidedBy: str = Field(min_length=1, max_length=100)


class ReconciliationQuery(BaseModel):
    fromDate: date
    toDate: date


class WebhookSubscription(BaseModel):
    reId: str = Field(min_length=1, max_length=10)
    url: HttpUrl
    events: list[str] = Field(min_length=1)
    signingKeyRef: str = Field(min_length=1, max_length=255)
    active: bool = True
