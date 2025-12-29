from pydantic import BaseModel, Field, field_validator
from typing import Literal, List, Optional
from datetime import datetime


class Resource(BaseModel):
    """Normalized resource model from agent."""
    id: str
    kind: Literal["compute", "storage", "container", "process"]
    state: Literal["running", "stopped", "unused", "unattached"]
    age_days: float
    monthly_cost: float
    cpu_util: Optional[float] = None
    size_gb: Optional[float] = None
    name: Optional[str] = None
    
    @field_validator('age_days', 'monthly_cost')
    @classmethod
    def must_be_non_negative(cls, v):
        if v < 0:
            raise ValueError('must be non-negative')
        return v


class AnalysisRequest(BaseModel):
    """Request payload from agent."""
    resources: List[Resource]


class Finding(BaseModel):
    """Single optimization finding."""
    resource_id: str
    resource_kind: str
    issue_type: str
    severity: Literal["high", "medium", "low"]
    description: str
    potential_savings_monthly: float
    confidence: float = Field(ge=0.0, le=1.0)
    recommendation: str
    rule_triggered: str


class Summary(BaseModel):
    """Cost summary metrics."""
    total_resources: int
    total_monthly_cost: float
    potential_monthly_savings: float
    waste_percentage: float
    high_confidence_savings: float


class AnalysisResponse(BaseModel):
    """Backend analysis response."""
    summary: Summary
    findings: List[Finding]
    analyzed_at: datetime = Field(default_factory=datetime.utcnow)
    total_findings: int
