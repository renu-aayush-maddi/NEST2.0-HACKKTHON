from fastapi import APIRouter

router = APIRouter(prefix="/edc", tags=["EDC"])

@router.get("/health")
async def health_check():
    return {"status": "ok", "component": "edc"}
