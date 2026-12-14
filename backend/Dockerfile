FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0
WORKDIR /app

# Les dépendances seules d'abord : la couche reste en cache tant que le lock ne change pas.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev


FROM python:3.13-slim

RUN useradd --system --uid 10001 --no-create-home app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=app
WORKDIR /app

# Fichiers détenus par root : le processus peut les lire, pas les modifier.
COPY --from=builder /app/.venv .venv
COPY app app
COPY migrations migrations

USER 10001
EXPOSE 8000
# --timeout : le premier import Strava peut dépasser les 30 s par défaut.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "120", "--no-control-socket", "app:create_app()"]
