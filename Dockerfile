FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html vite.config.js ./
COPY src ./src
RUN npm run build

FROM python:3.12-slim-bookworm AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_MODE=demo \
    PORT=8000 \
    DATABASE_PATH=/app/data/arthsaathi.db \
    UPLOAD_DIR=/app/data/uploads \
    CHROMA_DIR=/app/data/chroma_db \
    STATIC_DIR=/app/dist \
    LANGCHAIN_TRACING_V2=false \
    LANGSMITH_TRACING=false
WORKDIR /app
COPY backend/requirements.lock.txt ./requirements.lock.txt
RUN pip install -r requirements.lock.txt \
    && useradd --create-home --uid 1000 appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app
COPY --chown=appuser:appuser backend ./backend
COPY --from=frontend --chown=appuser:appuser /build/dist ./dist
USER appuser
EXPOSE 8000
CMD ["python", "backend/run.py"]
