from uuid import UUID

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect, status
from starlette.concurrency import run_in_threadpool

from app.contexts.tracking.api.dependencies import LiveHubDep, TrackingServiceDep
from app.contexts.tracking.api.schemas import (
    EtaOut,
    PositionIn,
    PositionOut,
    live_position_message,
)
from app.contexts.tracking.infrastructure.repository import SqlAlchemyPositionRepository
from app.shared.api.dependencies import CurrentUser, DriverUser, StaffReader
from app.shared.domain.errors import AuthenticationFailed

router = APIRouter(prefix="/tracking", tags=["tracking"])


@router.post("/trips/{trip_id}/positions", response_model=PositionOut, status_code=status.HTTP_201_CREATED)
def report_position(
    trip_id: UUID,
    payload: PositionIn,
    user: DriverUser,
    service: TrackingServiceDep,
    hub: LiveHubDep,
) -> PositionOut:
    """El celular del conductor envía su GPS mientras el viaje está en curso."""
    report = service.record_from_driver(user.user_id, trip_id, payload.to_input())
    hub.publish_threadsafe(trip_id, live_position_message(report))
    return PositionOut.from_domain(report)


@router.get("/trips/{trip_id}/position", response_model=PositionOut)
def latest_trip_position(trip_id: UUID, _: CurrentUser, service: TrackingServiceDep):
    return PositionOut.from_domain(service.latest_for_trip(trip_id))


@router.get("/trips/{trip_id}/history", response_model=list[PositionOut])
def trip_history(
    trip_id: UUID,
    _: CurrentUser,
    service: TrackingServiceDep,
    limit: int = Query(default=200, ge=1, le=2000),
):
    return [PositionOut.from_domain(r) for r in service.history(trip_id, limit)]


@router.get("/trips/{trip_id}/eta", response_model=EtaOut)
def eta_to_stop(trip_id: UUID, stop_id: UUID, _: CurrentUser, service: TrackingServiceDep):
    return EtaOut.from_domain(trip_id, stop_id, service.eta_to_stop(trip_id, stop_id))


@router.get("/vehicles/{vehicle_id}/position", response_model=PositionOut)
def latest_vehicle_position(vehicle_id: UUID, _: StaffReader, service: TrackingServiceDep):
    return PositionOut.from_domain(service.latest_for_vehicle(vehicle_id))


def _account_is_active(app, user_id: UUID) -> bool:
    with app.state.database.session_factory() as session:
        return app.state.account_status(session, user_id)


def _latest_position(database, trip_id: UUID):
    with database.session_factory() as session:
        return SqlAlchemyPositionRepository(session).latest_for_trip(trip_id)


@router.websocket("/trips/{trip_id}/live")
async def live_trip(websocket: WebSocket, trip_id: UUID, token: str = Query(...)):
    """Canal en vivo del viaje. El token va como parámetro porque los clientes
    WebSocket de React Native no siempre permiten encabezados personalizados.

    Mensajes: ``{"type": "position", ...}`` y ``{"type": "trip_status", ...}``.
    """
    app = websocket.app
    try:
        claims = app.state.token_service.decode(token)
    except AuthenticationFailed:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    if not await run_in_threadpool(_account_is_active, app, claims.user_id):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    hub = app.state.live_hub
    await hub.connect(trip_id, websocket)
    try:
        # Envía de inmediato la última ubicación conocida.
        latest = await run_in_threadpool(_latest_position, app.state.database, trip_id)
        if latest is not None:
            await websocket.send_json(live_position_message(latest))
        while True:
            await websocket.receive_text()  # mantiene viva la conexión (ping del cliente)
    except WebSocketDisconnect:
        pass
    finally:
        hub.disconnect(trip_id, websocket)
