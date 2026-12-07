from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "notifications", "status": "ok"}
