from fastapi import APIRouter

router = APIRouter(prefix="/riders", tags=["riders"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "riders", "status": "ok"}
