# syntax=docker/dockerfile:1

# Local development image; the build context is the repository root.
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Installed in their own layer so code changes reuse the cache.
COPY requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt

COPY alembic.ini ./
COPY alembic ./alembic
COPY backend ./backend

RUN useradd --no-create-home --uid 10001 app

USER app

# The modules are run from here, as on the host (python -m pipeline.run).
WORKDIR /app/backend

EXPOSE 8000

# Applies the migrations before starting the API.
CMD ["sh", "-c", "alembic -c ../alembic.ini upgrade head && exec uvicorn api:app --host 0.0.0.0 --port 8000"]
