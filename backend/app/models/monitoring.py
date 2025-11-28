from sqlalchemy import Column, Integer, String, Date, Text, ForeignKey
from sqlalchemy.orm import relationship

from .base import Base


class MonitoringLog(Base):
    __tablename__ = "monitoring_logs"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)

    cra_name = Column(String, nullable=False)
    visit_type = Column(String, nullable=False)  # "On-site" / "Remote"
    visit_date = Column(Date, nullable=False)
    key_findings = Column(Text, nullable=False)
    action_items = Column(Text, nullable=False)
    status = Column(String, nullable=False)

    site = relationship("Site", back_populates="monitoring_logs")
