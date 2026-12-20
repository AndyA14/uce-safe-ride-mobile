from datetime import UTC, datetime, timedelta, timezone

# Hora de Ecuador continental (UTC−5, sin horario de verano). Los horarios que eligen los
# usuarios ("recordarme a las 07:25") están en esta zona.
LOCAL_TZ = timezone(timedelta(hours=-5), "ECT")


def utc_now() -> datetime:
    return datetime.now(UTC)


def as_utc(value: datetime) -> datetime:
    """Normaliza una fecha a UTC (SQLite devuelve fechas sin zona horaria)."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)
