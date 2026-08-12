# AI Talhelix - Backend API
FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY context ./context

RUN pip install --no-cache-dir .

# ---- Backend image ----
FROM base AS backend
EXPOSE 8000
CMD ["python", "-m", "src.main"]
