from fastapi import FastAPI,APIRouter, Depends

from .core.config import settings
from sqlalchemy.orm import Session
from .api.v1 import edc, lab, site_ops, monitoring, insight
from typing import List, Dict, Any


from .core.database import get_db
from .models.site_ops import Study, Site, SiteMetric
from .models.monitoring import MonitoringLog

app = FastAPI(title=settings.PROJECT_NAME)
router = APIRouter(tags=["site-ops"])

app.include_router(edc.router, prefix="/api/v1")
app.include_router(lab.router, prefix="/api/v1")
app.include_router(site_ops.router, prefix="/api/v1")
app.include_router(monitoring.router, prefix="/api/v1")
app.include_router(insight.router, prefix="/api/v1")
app.include_router(site_ops.router, prefix="/api/v1")

@app.get("/health")
async def root_health():
    return {"status": "ok", "service": settings.PROJECT_NAME}

@app.get("/sites/summary")
def sites_summary(db: Session = Depends(get_db)) -> Dict[str, List[Dict[str, Any]]]:
    sites = db.query(Site).all()
    results: List[Dict[str, Any]] = []

    for site in sites:
        latest_subjects = (
            db.query(SiteMetric)
            .filter(
                SiteMetric.site_id == site.id,
                SiteMetric.metric_name == "Total Subjects Enrolled",
            )
            .order_by(SiteMetric.metric_date.desc())
            .first()
        )

        latest_open_queries = (
            db.query(SiteMetric)
            .filter(
                SiteMetric.site_id == site.id,
                SiteMetric.metric_name == "Open Queries",
            )
            .order_by(SiteMetric.metric_date.desc())
            .first()
        )

        last_visit = (
            db.query(MonitoringLog)
            .filter(MonitoringLog.site_id == site.id)
            .order_by(MonitoringLog.visit_date.desc())
            .first()
        )

        # study relationship may or may not be configured; be safe
        study_code = None
        study_phase = None
        if hasattr(site, "study") and isinstance(site.study, Study):
            study_code = site.study.code
            study_phase = site.study.phase

        results.append(
            {
                "study_id": site.study_id,
                "study_code": study_code,
                "study_phase": study_phase,
                "site_id": site.id,
                "site_code": site.site_code,
                "country": site.country,
                "city": site.city,
                "status": site.status,
                "subjects_enrolled": int(latest_subjects.metric_value)
                if latest_subjects
                else 0,
                "open_queries": int(latest_open_queries.metric_value)
                if latest_open_queries
                else 0,
                "last_monitoring_visit": (
                    last_visit.visit_date.isoformat() if last_visit else None
                ),
                "last_monitoring_status": last_visit.status if last_visit else None,
            }
        )

    return {"sites": results}
