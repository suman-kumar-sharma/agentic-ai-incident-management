from typing import Literal
from pydantic import BaseModel, Field

class IncidentRequest(BaseModel):
    incident_id: str
    service: str
    summary: str
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    logs: list[str] = Field(default_factory=list)
    metrics: dict[str, float] = Field(default_factory=dict)

class ApprovalRequest(BaseModel):
    approved: bool
    reviewer: str = "human-evaluator"
    comment: str = ""
