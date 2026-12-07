from fastapi import APIRouter

router = APIRouter(prefix="/fleet", tags=["fleet"])


@router.get("/status")
def status() -> dict[str, str]:
    return {"context": "fleet", "status": "ok"}
