from fastapi import APIRouter

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "devices", "status": "ok"}
