from pydantic import BaseModel, Field


class Tenant(BaseModel):
    reId: str = Field(max_length=10)
    companyName: str
    clientId: str
    status: str = "ACTIVE"
