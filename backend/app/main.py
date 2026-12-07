from fastapi import FastAPI

from app.contexts.identity.api.router import router as identity_router
from app.contexts.fleet.api.router import router as fleet_router
from app.contexts.transit.api.router import router as transit_router
from app.contexts.riders.api.router import router as riders_router
from app.contexts.trips.api.router import router as trips_router
from app.contexts.tracking.api.router import router as tracking_router
from app.contexts.devices.api.router import router as devices_router
from app.contexts.notifications.api.router import router as notifications_router
from app.shared.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")

app.include_router(identity_router, prefix="/api/v1")
app.include_router(fleet_router, prefix="/api/v1")
app.include_router(transit_router, prefix="/api/v1")
app.include_router(riders_router, prefix="/api/v1")
app.include_router(trips_router, prefix="/api/v1")
app.include_router(tracking_router, prefix="/api/v1")
app.include_router(devices_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
