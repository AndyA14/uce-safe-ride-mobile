from fastapi import APIRouter

router = APIRouter(prefix="/identity", tags=["identity"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "identity", "status": "ok"}
