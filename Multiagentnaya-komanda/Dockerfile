# ============================================================
# AutoKulibin — Dockerfile (multi-stage)
# ============================================================
# Stage 1: Build dependencies
# Stage 2: Runtime (slim image)
# ============================================================

# -------------------------------------------
# Stage 1: Dependencies
# -------------------------------------------
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# -------------------------------------------
# Stage 2: Runtime
# -------------------------------------------
FROM python:3.12-slim AS runtime

# Create non-root user
RUN groupadd -r autokulibin && useradd -r -g autokulibin -d /home/autokulibin autokulibin

WORKDIR /app

# Copy installed dependencies from builder
COPY --from=builder /install /usr/local

# Copy application code
COPY . .

# Set environment
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    GIGACHAT_MOCK=true \
    PORT=8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Switch to non-root user
USER autokulibin

# Expose port
EXPOSE 8000

# Run the application
CMD ["python", "main.py"]
