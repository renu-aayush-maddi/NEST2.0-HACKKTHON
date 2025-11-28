from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from .base import Base


class EDCRecord(Base):
    __tablename__ = "edc_records"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    subject_id = Column(String, nullable=False, index=True)
    visit_name = Column(String, nullable=False)
    form_name = Column(String, nullable=False)
    field_name = Column(String, nullable=False)
    field_value = Column(String, nullable=True)
    is_query_open = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)

    site = relationship("Site", back_populates="edc_records")
