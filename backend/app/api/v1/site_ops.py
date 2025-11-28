# from fastapi import APIRouter

# router = APIRouter(prefix="/site-ops", tags=["Site Ops"])

# @router.get("/health")
# async def health_check():
#     return {"status": "ok", "component": "site_ops"}



# backend/app/api/v1/site_ops.py

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from ...core.database import get_db
from ... import models

router = APIRouter(tags=["Site & Study Operations"])


# ---------- 1. List all studies with basic rollup metrics ----------
@router.get("/studies")
def list_studies(db: Session = Depends(get_db)):
    studies = db.query(models.Study).all()

    result = []
    for s in studies:
        sites = db.query(models.Site).filter(models.Site.study_id == s.id).all()
        site_ids = [site.id for site in sites] or [-1]  # avoid empty IN ()

        # Total subjects enrolled (sum over all time)
        total_subjects = (
            db.query(func.coalesce(func.sum(models.SiteMetric.metric_value), 0.0))
            .filter(
                models.SiteMetric.site_id.in_(site_ids),
                models.SiteMetric.metric_name == "Total Subjects Enrolled",
            )
            .scalar()
        )

        # Current open queries (latest date per site; simple approximation)
        open_queries = (
            db.query(func.coalesce(func.sum(models.SiteMetric.metric_value), 0.0))
            .filter(
                models.SiteMetric.site_id.in_(site_ids),
                models.SiteMetric.metric_name == "Open Queries",
            )
            .scalar()
        )

        result.append(
            {
                "id": s.id,
                "code": s.code,
                "name": s.name,
                "phase": s.phase,
                "therapeutic_area": s.therapeutic_area,
                "status": s.status,
                "start_date": s.start_date,
                "end_date": s.end_date,
                "site_count": len(sites),
                "total_subjects_enrolled": float(total_subjects or 0),
                "open_queries": float(open_queries or 0),
            }
        )

    return {"studies": result}


# ---------- 2. List sites (optionally filter by study) ----------
@router.get("/sites")
def list_sites(study_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(models.Site)
    if study_id is not None:
        query = query.filter(models.Site.study_id == study_id)

    sites = query.all()

    result = []
    for site in sites:
        result.append(
            {
                "id": site.id,
                "study_id": site.study_id,
                "site_code": site.site_code,
                "country": site.country,
                "city": site.city,
                "principal_investigator": site.principal_investigator,
                "status": site.status,
            }
        )

    return {"sites": result}


# ---------- 3. Site-level summary dashboard ----------
@router.get("/sites/{site_id}/summary")
def site_summary(site_id: int, db: Session = Depends(get_db)):
    site = db.query(models.Site).filter(models.Site.id == site_id).first()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    # Enrollment trend and query counts from SiteMetric
    metrics = (
        db.query(models.SiteMetric)
        .filter(models.SiteMetric.site_id == site_id)
        .order_by(models.SiteMetric.metric_date.asc())
        .all()
    )

    enrollment_series = []
    open_queries_series = []
    resolved_queries_series = []

    for m in metrics:
        if m.metric_name == "Total Subjects Enrolled":
            enrollment_series.append(
                {"date": m.metric_date.isoformat(), "value": float(m.metric_value)}
            )
        elif m.metric_name == "Open Queries":
            open_queries_series.append(
                {"date": m.metric_date.isoformat(), "value": float(m.metric_value)}
            )
        elif m.metric_name == "Resolved Queries":
            resolved_queries_series.append(
                {"date": m.metric_date.isoformat(), "value": float(m.metric_value)}
            )

    # Recent monitoring visits
    monitoring_logs = (
        db.query(models.MonitoringLog)
        .filter(models.MonitoringLog.site_id == site_id)
        .order_by(models.MonitoringLog.visit_date.desc())
        .limit(10)
        .all()
    )

    monitoring_items = [
        {
            "id": log.id,
            "cra_name": log.cra_name,
            "visit_type": log.visit_type,
            "visit_date": log.visit_date.isoformat() if log.visit_date else None,
            "key_findings": log.key_findings,
            "status": log.status,
        }
        for log in monitoring_logs
    ]

    # Basic abnormal lab rate (how many abnormal labs vs total)
    total_labs = (
        db.query(func.count(models.LabReport.id))
        .filter(models.LabReport.site_id == site_id)
        .scalar()
    )

    abnormal_labs = (
        db.query(func.count(models.LabReport.id))
        .filter(
            models.LabReport.site_id == site_id,
            models.LabReport.flag.in_(["High", "Low"]),
        )
        .scalar()
    )

    abnormal_rate = float(abnormal_labs or 0) / float(total_labs or 1)

    return {
        "site": {
            "id": site.id,
            "study_id": site.study_id,
            "site_code": site.site_code,
            "country": site.country,
            "city": site.city,
            "principal_investigator": site.principal_investigator,
            "status": site.status,
        },
        "metrics": {
            "enrollment_trend": enrollment_series,
            "open_queries_trend": open_queries_series,
            "resolved_queries_trend": resolved_queries_series,
            "abnormal_lab_rate": abnormal_rate,
        },
        "monitoring_logs": monitoring_items,
    }
