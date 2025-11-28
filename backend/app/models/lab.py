from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship

from .base import Base


class LabReport(Base):
    __tablename__ = "lab_reports"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    subject_id = Column(String, nullable=False, index=True)

    sample_collected_at = Column(DateTime, nullable=False)
    test_name = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)

    normal_low = Column(Float, nullable=False)
    normal_high = Column(Float, nullable=False)
    flag = Column(String, nullable=False)  # "Normal", "Low", "High"
    source_system = Column(String, nullable=False)

    site = relationship("Site", back_populates="lab_reports")
