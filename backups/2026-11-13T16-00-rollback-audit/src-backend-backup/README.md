# Autokulibin Backend

AI-агент «Автоконсультант АвтоКулибин» — Backend API.

## Structure

```
src/
├── app.py                  # FastAPI application with lifespan
├── core/                   # Core services
│   ├── config.py           # Pydantic settings
│   ├── database.py         # Database connection pool
│   ├── redis.py            # Redis connection manager
│   └── sse.py              # SSE (Server-Sent Events) manager
├── crypto/                 # Encryption services
│   └── encryption.py       # PII encryption (CF-12)
├── routers/                # API route handlers
│   └── health.py           # Health check endpoints
└── models/                 # SQLAlchemy models
```

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run migrations
alembic upgrade head

# Start development server
uvicorn src.app:app --reload --host 0.0.0.0 --port 8000
```

## Health Checks

- `GET /health/live` — Liveness probe
- `GET /health/ready` — Readiness probe (checks DB, Redis)
- `GET /health/` — Root health

## API Endpoints

- `POST /api/v1/auth/sms/request` — Request SMS code
- `POST /api/v1/auth/sms/verify` — Verify SMS code
- `POST /api/v1/diagnose` — Start diagnosis
- `GET /api/v1/diagnose/stream` — SSE streaming endpoint
- `GET /api/v1/parts/search` — Search parts
- `GET /api/v1/techcards/{id}` — Get techcard

## Testing

```bash
# Run unit tests
pytest tests/unit/ -v

# Run with coverage
pytest tests/unit/ -v --cov=src --cov-report=term-missing
```
