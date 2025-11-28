from sqlalchemy import Column, Integer, String, Date, Float, ForeignKey
from sqlalchemy.orm import relationship

from .base import Base


class Study(Base):
    __tablename__ = "studies"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    phase = Column(String, nullable=False)
    therapeutic_area = Column(String, nullable=False)
    status = Column(String, nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)

    sites = relationship("Site", back_populates="study")


class Site(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True)
    study_id = Column(Integer, ForeignKey("studies.id"), nullable=False)
    site_code = Column(String, nullable=False, index=True)
    country = Column(String, nullable=False)
    city = Column(String, nullable=False)
    principal_investigator = Column(String, nullable=False)
    status = Column(String, nullable=False)

    study = relationship("Study", back_populates="sites")
    metrics = relationship("SiteMetric", back_populates="site")
    edc_records = relationship("EDCRecord", back_populates="site")
    lab_reports = relationship("LabReport", back_populates="site")
    monitoring_logs = relationship("MonitoringLog", back_populates="site")


class SiteMetric(Base):
    __tablename__ = "site_metrics"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sites.id"), nullable=False)
    metric_date = Column(Date, nullable=False)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=False)

    site = relationship("Site", back_populates="metrics")
