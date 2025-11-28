from datetime import datetime
from pydantic import BaseModel

class SiteOperationalMetricBase(BaseModel):
    site_id: str
    metric_name: str
    metric_value: float
    recorded_at: datetime

class SiteOperationalMetricCreate(SiteOperationalMetricBase):
    pass

class SiteOperationalMetric(SiteOperationalMetricBase):
    id: int

    class Config:
        orm_mode = True
