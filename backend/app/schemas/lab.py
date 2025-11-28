from datetime import datetime
from typing import Any, Dict
from pydantic import BaseModel

class LabResultBase(BaseModel):
    subject_id: str
    test_name: str
    value: str
    units: str | None = None
    collected_at: datetime | None = None
    site_id: str | None = None
    metadata: Dict[str, Any] | None = None

class LabResultCreate(LabResultBase):
    pass

class LabResult(LabResultBase):
    id: int

    class Config:
        orm_mode = True
