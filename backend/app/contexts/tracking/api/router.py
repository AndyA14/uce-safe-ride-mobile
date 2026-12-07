from fastapi import APIRouter

router = APIRouter(prefix="/tracking", tags=["tracking"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "tracking", "status": "ok"}
