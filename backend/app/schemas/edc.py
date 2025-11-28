from datetime import datetime
from typing import Any, Dict
from pydantic import BaseModel

class EDCRecordBase(BaseModel):
    subject_id: str
    visit_name: str
    form_name: str
    data: Dict[str, Any]
    site_id: str | None = None

class EDCRecordCreate(EDCRecordBase):
    pass

class EDCRecord(EDCRecordBase):
    id: int
    created_at: datetime | None = None

    class Config:
        orm_mode = True
