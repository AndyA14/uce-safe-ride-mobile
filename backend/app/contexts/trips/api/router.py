from fastapi import APIRouter

router = APIRouter(prefix="/trips", tags=["trips"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "trips", "status": "ok"}
