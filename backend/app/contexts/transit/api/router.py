from fastapi import APIRouter

router = APIRouter(prefix="/transit", tags=["transit"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "transit", "status": "ok"}
