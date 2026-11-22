# =============================================================================
# FounderForge AI 2.0 — Production Multi-Stage Dockerfile
# =============================================================================
# Stage 1: Build React 18 SPA Frontend with Node 20
# Stage 2: Minimal, secure Python 3.12 runtime with non-root appuser
# Stage 3: Lightweight Nginx reverse proxy serving static assets & routing API
# =============================================================================

# -----------------------------------------------------------------------------
# Stage 1: Frontend Build
# -----------------------------------------------------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /build

# Install dependencies with frozen lockfile
COPY frontend/package*.json ./
RUN npm ci --prefer-offline --no-audit

# Copy source and build static distribution
COPY frontend/ ./
RUN npm run build

# -----------------------------------------------------------------------------
# Stage 2: Python Backend Runtime (Default / Production Target)
# -----------------------------------------------------------------------------
FROM python:3.12-slim AS backend

# Install runtime system packages (curl for container healthcheck)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Security: Create non-root system user and group (uid/gid: 10001)
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /bin/bash -m appuser

WORKDIR /app

# Install Python backend dependencies
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r backend/requirements.txt

# Copy backend source code, ML models, and Alembic configuration
COPY backend/ backend/
COPY ml/ ml/
COPY alembic.ini alembic.ini

# Copy frontend build distribution into backend image
COPY --from=frontend-builder /build/dist /app/frontend/dist

# Initialize required storage directories and set secure permissions
RUN mkdir -p /app/backend/backups /app/data /app/reports /app/ml/data/cache && \
    chown -R appuser:appgroup /app

# Switch to non-root execution
USER appuser

# Expose FastAPI backend port
EXPOSE 8000

# Environment defaults for production container
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    ENVIRONMENT=production \
    PORT=8000 \
    DATABASE_URL=sqlite:////app/data/founderforge.db

# Container healthcheck using hardened /health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

WORKDIR /app/backend

# Production entrypoint
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]

# -----------------------------------------------------------------------------
# Stage 3: Nginx Web Server / Reverse Proxy
# -----------------------------------------------------------------------------
FROM nginx:alpine AS web

# Copy frontend static build assets from Stage 1
COPY --from=frontend-builder /build/dist /usr/share/nginx/html

# Copy production Nginx reverse proxy configuration
COPY nginx/nginx.conf /etc/nginx/nginx.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
