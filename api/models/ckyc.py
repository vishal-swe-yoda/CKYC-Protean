from enum import StrEnum


class EntityType(StrEnum):
    individual = "INDIVIDUAL"
    legalEntity = "LEGAL_ENTITY"


class WorkflowStatus(StrEnum):
    pending = "PENDING"
    submitted = "SUBMITTED"
    completed = "COMPLETED"
    failed = "FAILED"
    probableMatch = "PROBABLE_MATCH"


class RequestType(StrEnum):
    search = "SEARCH"
    download = "DOWNLOAD"
    create = "CREATE"
    update = "UPDATE"
    reconciliation = "RECONCILIATION"
