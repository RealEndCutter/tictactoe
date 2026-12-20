ARG FRONTEND_STAGE=frontend
FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY src/frontend/package.json src/frontend/package-lock.json ./
RUN npm ci
COPY src/frontend/ ./
RUN npm run build

FROM scratch AS prebuilt
COPY dist/ /build/dist/

FROM ${FRONTEND_STAGE} AS assets

FROM python:3.13-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --no-create-home --user-group app
COPY src/backend/ ./backend/
COPY --from=assets /build/dist/ ./frontend/dist/
USER app
EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "32", "--no-control-socket", "--access-logfile", "-", "backend.main:app"]
