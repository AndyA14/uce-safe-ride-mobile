"""Registra en ``Base.metadata`` las tablas de todos los contextos."""

from app.contexts.conduct.infrastructure import orm as conduct_orm  # noqa: F401
from app.contexts.devices.infrastructure import orm as devices_orm  # noqa: F401
from app.contexts.fleet.infrastructure import orm as fleet_orm  # noqa: F401
from app.contexts.identity.infrastructure import orm as identity_orm  # noqa: F401
from app.contexts.inspections.infrastructure import orm as inspections_orm  # noqa: F401
from app.contexts.monitoring.infrastructure import orm as monitoring_orm  # noqa: F401
from app.contexts.notifications.infrastructure import orm as notifications_orm  # noqa: F401
from app.contexts.ratings.infrastructure import orm as ratings_orm  # noqa: F401
from app.contexts.riders.infrastructure import orm as riders_orm  # noqa: F401
from app.contexts.safety.infrastructure import orm as safety_orm  # noqa: F401
from app.contexts.support.infrastructure import orm as support_orm  # noqa: F401
from app.contexts.tracking.infrastructure import orm as tracking_orm  # noqa: F401
from app.contexts.transit.infrastructure import orm as transit_orm  # noqa: F401
from app.contexts.trips.infrastructure import orm as trips_orm  # noqa: F401
