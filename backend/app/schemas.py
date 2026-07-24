from datetime import datetime
from pydantic import BaseModel, Field


class ComplaintCreate(BaseModel):
    product_name: str = Field(min_length=2)
    batch_no: str = Field(min_length=2)
    customer_name: str = Field(min_length=2)
    country: str = "India"
    received_date: str
    description: str = Field(min_length=10)
    source: str = "Email"


class ComplaintUpdate(BaseModel):
    status: str | None = None
    severity: str | None = None


class ComplaintOut(ComplaintCreate):
    id: int
    complaint_no: str
    status: str
    severity: str
    category: str
    ai_summary: str | None = None
    ai_reasoning: str | None = None
    created_at: datetime
    model_config = {"from_attributes": True}


class AIAnalysis(BaseModel):
    severity: str
    category: str
    summary: str
    reasoning: str
    completeness: list[str]
    duplicate_candidates: list[str]
    capa_recommendation: str
