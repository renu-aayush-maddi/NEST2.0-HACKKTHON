# backend/app/models.py
from datetime import datetime, date
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Text,
)
from sqlalchemy.orm import relationship

from .models import Base


class Study(Base):
    __tablename__ = "studies"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    phase = Column(String(20), nullable=True)  # e.g. Phase II, Phase III
    therapeutic_area = Column(String(100), nullable=True)
    status = Column(String(50), nullable=True)  # e.g. Ongoing, Completed
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)

    sites = relationship("Site", back_populates="study")


class Site(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"), nullable=False)
    site_code = Column(String(50), index=True, nullable=False)
    country = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    principal_investigator = Column(String(255), nullable=True)
    status = Column(String(50), nullable=True)  # e.g. Active, On Hold

    study = relationship("Study", back_populates="sites")
    edc_records = relationship("EDCRecord", back_populates="site")
    lab_reports = relationship("LabReport", back_populates="site")
    site_metrics = relationship("SiteMetric", back_populates="site")
    monitoring_logs = relationship("MonitoringLog", back_populates="site")


class EDCRecord(Base):
    """
    Electronic Data Capture (CRF data, queries etc.)
    """
    __tablename__ = "edc_records"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    subject_id = Column(String(50), index=True, nullable=False)
    visit_name = Column(String(100), nullable=False)      # e.g. Screening, Week 4
    form_name = Column(String(100), nullable=False)       # e.g. Vital Signs
    field_name = Column(String(100), nullable=False)      # e.g. Systolic BP
    field_value = Column(String(255), nullable=True)
    is_query_open = Column(Integer, default=0)            # 0 / 1 flag
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    site = relationship("Site", back_populates="edc_records")


class LabReport(Base):
    """
    Central/local lab data.
    """
    __tablename__ = "lab_reports"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    subject_id = Column(String(50), index=True, nullable=False)
    sample_collected_at = Column(DateTime, nullable=True)
    test_name = Column(String(100), nullable=False)       # e.g. Hemoglobin
    value = Column(Float, nullable=True)
    unit = Column(String(50), nullable=True)
    normal_low = Column(Float, nullable=True)
    normal_high = Column(Float, nullable=True)
    flag = Column(String(20), nullable=True)              # Low / High / Normal
    source_system = Column(String(100), nullable=True)    # e.g. Central Lab, Local Lab

    site = relationship("Site", back_populates="lab_reports")


class SiteMetric(Base):
    """
    Operational KPIs per site per day.
    """
    __tablename__ = "site_metrics"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    metric_date = Column(Date, nullable=False)
    metric_name = Column(String(100), nullable=False)     # e.g. Queries Open, Enrolled Subjects
    metric_value = Column(Float, nullable=False)

    site = relationship("Site", back_populates="site_metrics")


class MonitoringLog(Base):
    """
    CRA monitoring visits, findings, and actions.
    """
    __tablename__ = "monitoring_logs"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    cra_name = Column(String(255), nullable=True)
    visit_type = Column(String(100), nullable=True)       # e.g. On-site, Remote
    visit_date = Column(Date, nullable=False)
    key_findings = Column(Text, nullable=True)
    action_items = Column(Text, nullable=True)
    status = Column(String(50), nullable=True)            # e.g. Open, Closed

    site = relationship("Site", back_populates="monitoring_logs")
