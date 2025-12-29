from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime


class Resource(BaseModel):
    """Normalized resource model for backend."""
    id: str
    kind: Literal["compute", "storage", "container", "process"]
    state: Literal["running", "stopped", "unused", "unattached"]
    age_days: float
    monthly_cost: float
    cpu_util: Optional[float] = None
    size_gb: Optional[float] = None
    name: Optional[str] = None


class AnalysisPayload(BaseModel):
    """Payload sent to backend."""
    resources: list[Resource]
