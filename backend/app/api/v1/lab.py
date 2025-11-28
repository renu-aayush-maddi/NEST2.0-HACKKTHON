from fastapi import APIRouter

router = APIRouter(prefix="/lab", tags=["Lab"])

@router.get("/health")
async def health_check():
    return {"status": "ok", "component": "lab"}
