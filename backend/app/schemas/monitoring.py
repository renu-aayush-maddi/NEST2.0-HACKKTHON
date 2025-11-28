from datetime import datetime
from typing import Any, Dict
from pydantic import BaseModel

class MonitoringLogBase(BaseModel):
    cra_id: str | None = None
    site_id: str | None = None
    visit_date: datetime | None = None
    issue_type: str | None = None
    severity: str | None = None
    details: Dict[str, Any] | None = None

class MonitoringLogCreate(MonitoringLogBase):
    pass

class MonitoringLog(MonitoringLogBase):
    id: int

    class Config:
        orm_mode = True
