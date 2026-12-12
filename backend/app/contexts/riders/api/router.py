from uuid import UUID

from fastapi import APIRouter, status

from app.contexts.riders.api.dependencies import RiderServiceDep
from app.contexts.riders.api.schemas import (
    CustomRouteIn,
    CustomRouteOut,
    CustomRouteUpdateIn,
    FavouriteIn,
    FavouriteOut,
    ProfileOut,
    ProfileUpdateIn,
    UsageOut,
)
from app.shared.api.dependencies import StudentUser

router = APIRouter(prefix="/riders/me", tags=["riders"])


@router.get("", response_model=ProfileOut)
def my_profile(user: StudentUser, service: RiderServiceDep) -> ProfileOut:
    return ProfileOut.from_domain(service.profile(user.user_id))


@router.patch("", response_model=ProfileOut)
def update_my_profile(payload: ProfileUpdateIn, user: StudentUser, service: RiderServiceDep) -> ProfileOut:
    profile = service.update_contact(user.user_id, **payload.model_dump(exclude_unset=True))
    return ProfileOut.from_domain(profile)


@router.get("/favourites", response_model=list[FavouriteOut])
def my_favourites(user: StudentUser, service: RiderServiceDep) -> list[FavouriteOut]:
    return [FavouriteOut.from_domain(f) for f in service.profile(user.user_id).favourites]


@router.post("/favourites", response_model=FavouriteOut, status_code=status.HTTP_201_CREATED)
def add_favourite(payload: FavouriteIn, user: StudentUser, service: RiderServiceDep) -> FavouriteOut:
    return FavouriteOut.from_domain(service.add_favourite(user.user_id, payload.route_id, payload.alias))


@router.delete("/favourites/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favourite(route_id: UUID, user: StudentUser, service: RiderServiceDep) -> None:
    service.remove_favourite(user.user_id, route_id)


@router.get("/custom-routes", response_model=list[CustomRouteOut])
def my_custom_routes(user: StudentUser, service: RiderServiceDep) -> list[CustomRouteOut]:
    return [CustomRouteOut.from_domain(r) for r in service.profile(user.user_id).custom_routes]


@router.post("/custom-routes", response_model=CustomRouteOut, status_code=status.HTTP_201_CREATED)
def add_custom_route(payload: CustomRouteIn, user: StudentUser, service: RiderServiceDep) -> CustomRouteOut:
    route = service.add_custom_route(
        user.user_id, payload.name, payload.origin.to_domain(), payload.destination.to_domain()
    )
    return CustomRouteOut.from_domain(route)


@router.patch("/custom-routes/{route_id}", response_model=CustomRouteOut)
def update_custom_route(
    route_id: UUID, payload: CustomRouteUpdateIn, user: StudentUser, service: RiderServiceDep
) -> CustomRouteOut:
    route = service.update_custom_route(
        user.user_id,
        route_id,
        name=payload.name,
        origin=payload.origin.to_domain() if payload.origin else None,
        destination=payload.destination.to_domain() if payload.destination else None,
    )
    return CustomRouteOut.from_domain(route)


@router.delete("/custom-routes/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_custom_route(route_id: UUID, user: StudentUser, service: RiderServiceDep) -> None:
    service.remove_custom_route(user.user_id, route_id)


@router.get("/usage", response_model=list[UsageOut])
def my_usage(user: StudentUser, service: RiderServiceDep, limit: int = 5) -> list[UsageOut]:
    profile = service.profile(user.user_id)
    return [UsageOut.from_domain(u) for u in profile.most_used_routes(max(1, min(limit, 20)))]
