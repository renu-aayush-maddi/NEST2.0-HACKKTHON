from fastapi import APIRouter

router = APIRouter(prefix="/insights", tags=["Insights"])

@router.get("/health")
async def health_check():
    return {"status": "ok", "component": "insight_engine"}
