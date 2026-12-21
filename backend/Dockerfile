FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
# Migraciones de la base: la API las aplica al arrancar (Database.migrate).
COPY alembic.ini ./
COPY migrations ./migrations

RUN useradd --create-home api && chown -R api /app
USER api

EXPOSE 8000
# Render y Railway indican en PORT el puerto donde escuchar; sin PORT (Docker local, Fly.io) es 8000.
# "exec" deja a uvicorn como proceso principal para que reciba la señal de apagado.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
