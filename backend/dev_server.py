"""
Minimal dev server — no DB/Redis required.
Use for testing web prototype API calls.
All endpoints return mock data.

Run: python dev_server.py
Open: http://localhost:8000
Serves: API endpoints + static files from src/web/
"""
import asyncio
import os
import time
import uuid
import json
from typing import Any
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from starlette.staticfiles import StaticFiles

app = FastAPI(title="Autokulibin Dev Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-Memory Store ──────────────────────────────────────────────

auth_sessions: dict[str, dict[str, Any]] = {}

# Initialize cars with UNIQUE IDs — generated lazily on first API call
_cars_initialized = False


def _init_cars():
    """Initialize cars with unique UUIDs on first call."""
    global _cars_initialized
    if not _cars_initialized:
        cars.clear()
        cars.extend([
            {"car_id": str(uuid.uuid4()), "user_id": "user-1",
             "make": "Toyota", "model": "Camry", "year": 2020,
             "color": "Белый", "plate": "AHK123", "mileage": 45230,
             "engine": "2.5L", "is_primary": True},
            {"car_id": str(uuid.uuid4()), "user_id": "user-1",
             "make": "Kia", "model": "Rio", "year": 2019,
             "color": "Серый", "plate": "MNO456", "mileage": 78900,
             "engine": "1.6L", "is_primary": False},
            {"car_id": str(uuid.uuid4()), "user_id": "user-1",
             "make": "Hyundai", "model": "Solaris", "year": 2021,
             "color": "Чёрный", "plate": "PQR789", "mileage": 23100,
             "engine": "1.6L", "is_primary": False},
        ])
        _cars_initialized = True
        print(f"[Cars] Initialized {len(cars)} cars with unique IDs: {[c['car_id'] for c in cars]}")


# Initialize cars list empty — will be populated on first API call
cars: list[dict[str, Any]] = []

# Soft-deleted collections: keyed by collection_id → deleted collection dict with expires_at
deleted_collections: dict[str, dict[str, Any]] = {}

# Billing payments history
billing_payments: list[dict[str, Any]] = [
    {
        "payment_id": "pay-001", "amount": 4890, "method": "card",
        "status": "success", "created_at": "2026-11-05T14:30:00",
        "idempotency_key": "idem-001",
    },
    {
        "payment_id": "pay-002", "amount": 12500, "method": "sbp",
        "status": "success", "created_at": "2026-11-03T10:15:00",
        "idempotency_key": "idem-002",
    },
    {
        "payment_id": "pay-003", "amount": 8700, "method": "card",
        "status": "failed", "created_at": "2026-10-28T18:45:00",
        "idempotency_key": "idem-003",
    },
]

# Techcard regeneration progress: keyed by techcard_id → progress state
techcard_progress: dict[str, dict[str, Any]] = {}

# User profiles: keyed by user_id
user_profiles: dict[str, dict[str, Any]] = {
    "user-1": {
        "user_id": "user-1",
        "display_name": "Иван Петров",
        "phone": "+7 (999) 123-45-67",
        "created_at": "2026-10-01",
    },
}

# SMS rate limiting: keyed by phone -> [timestamps]
sms_rate_limit: dict[str, list[float]] = {}

# Mock parts catalog for analogs lookup
_parts_catalog: list[dict[str, Any]] = [
    {"part_id": "p1", "name": "Амортизатор Kayaba", "article": "KBL-339172", "price": 4890, "brand": "Kayaba", "category": "suspension"},
    {"part_id": "p2", "name": "Амортизатор SACHS", "article": "313-178", "price": 5150, "brand": "SACHS", "category": "suspension"},
    {"part_id": "p3", "name": "Амортизатор Monroe", "article": "RD-4821", "price": 4200, "brand": "Monroe", "category": "suspension"},
    {"part_id": "p4", "name": "Колодки передние Brembo", "article": "P85075", "price": 3200, "brand": "Brembo", "category": "brakes"},
    {"part_id": "p5", "name": "Колодки передние TRW", "article": "GDB1550", "price": 2800, "brand": "TRW", "category": "brakes"},
    {"part_id": "p6", "name": "Колодки передние Pagid", "article": "RDS1636", "price": 2450, "brand": "Pagid", "category": "brakes"},
    {"part_id": "p7", "name": "Ремень генератора Gates", "article": "6PK1015", "price": 1800, "brand": "Gates", "category": "belt"},
    {"part_id": "p8", "name": "Ремень генератора Continental", "article": "6PK1015", "price": 1650, "brand": "Continental", "category": "belt"},
]

# ── Helpers ──────────────────────────────────────────────────────


def _now_ts() -> float:
    """Current timestamp for expiry calculations."""
    return time.time()


def collections_list() -> list[dict[str, Any]]:
    """Return all active (non-deleted) collections."""
    _init_cars()  # ensure cars are initialized for mock car_id refs
    return [
        {"collection_id": "c1", "name": "Тормозная система",
         "car_id": cars[0]["car_id"],
         "items": [
             {"part_id": "p4", "name": "Колодки передние Brembo", "article": "P85075", "price": 3200, "qty": 4},
             {"part_id": "p5", "name": "Колодки передние TRW", "article": "GDB1550", "price": 2800, "qty": 2},
         ],
         "total_price": 18400, "created_at": "2026-11-03T10:00:00"},
        {"collection_id": "c2", "name": "Подвеска",
         "car_id": cars[1]["car_id"],
         "items": [
             {"part_id": "p1", "name": "Амортизатор Kayaba", "article": "KBL-339172", "price": 4890, "qty": 2},
         ],
         "total_price": 9780, "created_at": "2026-11-01T14:30:00"},
    ]


def paginate(items: list[Any], page: int, page_size: int) -> dict[str, Any]:
    """Standard paginated response: {items, total, page, page_size}."""
    total = len(items)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "items": items[start:end],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


def require_auth(request: Request) -> dict[str, Any]:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = auth_header[7:]
    if token not in auth_sessions:
        raise HTTPException(status_code=401, detail="Invalid token")
    return auth_sessions[token]


# ── Health ───────────────────────────────────────────────────────


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "service": "dev-server"}


# ── Auth ─────────────────────────────────────────────────────────


@app.post("/api/v1/auth/sms/request")
async def request_sms(request: Request):
    body = await request.json()
    phone = body.get("phone")

    # Rate limiting: max 3 requests per 300 seconds per phone
    now = time.time()
    if phone not in sms_rate_limit:
        sms_rate_limit[phone] = []
    # Clean old entries (>300 seconds)
    sms_rate_limit[phone] = [t for t in sms_rate_limit[phone] if now - t < 300]
    if len(sms_rate_limit[phone]) >= 3:
        retry_after = int(300 - (now - sms_rate_limit[phone][0]))
        return {"rate_limited": True, "retry_after_seconds": max(1, retry_after)}

    sms_rate_limit[phone].append(now)
    print(f"[MOCK] SMS code sent to {phone} → 482159")
    return {"message": "SMS-код отправлен", "code_expires_in_seconds": 300}


@app.post("/api/v1/auth/sms/verify")
async def verify_sms(request: Request):
    body = await request.json()
    if body.get("code") != "482159":
        raise HTTPException(status_code=400, detail="Неверный код")
    token = str(uuid.uuid4())
    auth_sessions[token] = {
        "phone": body.get("phone"),
        "display_name": "Иван Петров",
        "created_at": "2026-11-05",
    }
    return {
        "access_token": token,
        "refresh_token": token,
        "token_type": "bearer",
    }


@app.post("/api/v1/auth/token/refresh")
async def refresh_token(request: Request):
    body = await request.json()
    old_token = body.get("refresh_token")
    if old_token and old_token in auth_sessions:
        new_token = str(uuid.uuid4())
        auth_sessions[new_token] = auth_sessions.pop(old_token)
        return {
            "access_token": new_token,
            "refresh_token": new_token,
            "token_type": "bearer",
        }
    raise HTTPException(status_code=401, detail="Invalid refresh token")


@app.post("/api/v1/auth/logout")
def logout(request: Request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    auth_sessions.pop(token, None)
    return {}


@app.get("/api/v1/auth/me")
def get_me(request: Request):
    user = require_auth(request)
    return {
        "id": "user-1",
        "phone": user["phone"],
        "display_name": user["display_name"],
    }


# ── Dashboard ────────────────────────────────────────────────────


@app.get("/api/v1/dashboard")
def get_dashboard(request: Request):
    """R-12: Return primary car and last diagnoses for dashboard."""
    user = require_auth(request)
    _init_cars()  # ensure cars are initialized

    # Return primary car (first one with is_primary=True, or first car)
    primary_car = None
    for car in cars:
        if car.get("is_primary"):
            primary_car = car
            break
    if not primary_car and cars:
        primary_car = cars[0]

    # Return last 3 diagnoses
    last_diagnoses = [
        {
            "diagnosis_id": "diag-1",
            "query": "Стучит подвеска",
            "date": "2026-11-05",
            "confidence": 0.72,
            "status": "complete",
        },
        {
            "diagnosis_id": "diag-2",
            "query": "Не включается кондиционер",
            "date": "2026-10-28",
            "confidence": 0.89,
            "status": "complete",
        },
        {
            "diagnosis_id": "diag-3",
            "query": "Свистит ремень при запуске",
            "date": "2026-10-15",
            "confidence": 0.65,
            "status": "complete",
        },
    ]

    return {
        "primary_car": primary_car,
        "last_diagnoses": last_diagnoses,
    }


# ── Cars ─────────────────────────────────────────────────────────


@app.get("/api/v1/cars")
def list_cars(request: Request):
    require_auth(request)  # validate auth
    _init_cars()  # ensure cars are initialized with unique IDs
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    return paginate(cars, page, page_size)


@app.post("/api/v1/cars")
async def create_car(request: Request):
    user = require_auth(request)
    _init_cars()  # ensure cars are initialized
    body = await request.json()

    # Reset is_primary on all existing cars for this user
    existing_primary_ids = [c["car_id"] for c in cars if c.get("is_primary")]
    for car_id in existing_primary_ids:
        for c in cars:
            if c["car_id"] == car_id:
                c["is_primary"] = False
                break

    car = {
        "car_id": str(uuid.uuid4()),
        "user_id": "user-1",
        "make": body.get("make", "Unknown"),
        "model": body.get("model", ""),
        "year": body.get("year", 2000),
        "color": body.get("color", "—"),
        "plate": body.get("plate", ""),
        "mileage": body.get("mileage", 0),
        "engine": body.get("engine", "—"),
        "is_primary": True,  # New car is always primary
    }
    cars.append(car)
    return car


# ── Cars ─────────────────────────────────────────────────────────
# NOTE: Specific routes (set-primary) MUST be before generic ones
# (FastAPI matches routes in order; /cars/{id}/set-primary would
#  match against /cars/{id} first if ordered incorrectly)

@app.put("/api/v1/cars/{car_id}/set-primary")
def set_primary_car(car_id: str, request: Request):
    """R-08: Set car as primary for the user (reset all others)."""
    user = require_auth(request)
    _init_cars()  # ensure cars are initialized with unique IDs

    print(f"\n[set-primary] car_id='{car_id}' | Total cars: {len(cars)}")

    # First, reset all cars
    for c in cars:
        if c.get("is_primary"):
            c["is_primary"] = False

    # Then set target
    for car in cars:
        if car["car_id"] == car_id:
            car["is_primary"] = True
            print(f"[set-primary] SUCCESS: {car.get('make')} set as primary")
            return {"success": True}

    print(f"[set-primary] FAILED: car_id '{car_id}' not found")
    raise HTTPException(status_code=404, detail="Car not found")


@app.get("/api/v1/cars/{car_id}")
def get_car(car_id: str, request: Request):
    require_auth(request)
    _init_cars()  # ensure cars are initialized
    for car in cars:
        if car["car_id"] == car_id:
            return car
    raise HTTPException(status_code=404, detail="Car not found")


@app.delete("/api/v1/cars/{car_id}")
def delete_car(car_id: str, request: Request):
    global cars
    _init_cars()  # ensure cars are initialized
    cars = [c for c in cars if c["car_id"] != car_id]
    return {"ok": True}


# ── Diagnosis ────────────────────────────────────────────────────


@app.post("/api/v1/diagnose")
async def create_diagnosis(request: Request):
    body = await request.json()
    require_auth(request)
    return {"diagnosis_id": str(uuid.uuid4()), "status": "analyzing"}


@app.post("/api/v1/diagnose/{diagnosis_id}/confirm")
def confirm_diagnosis(diagnosis_id: str, request: Request):
    require_auth(request)
    return {"diagnosis_id": diagnosis_id, "status": "confirmed"}


@app.get("/api/v1/diagnose/{diagnosis_id}")
def get_diagnosis(diagnosis_id: str, request: Request):
    require_auth(request)
    return {
        "diagnosis_id": diagnosis_id,
        "status": "complete",
        "confidence": 0.72,
        "confidence_level": "HIGH",
        "causes": [
            {
                "name": "Амортизаторы",
                "description": "Проверить амортизаторы",
                "probability": 0.72,
                "parts_count": 4,
            },
            {
                "name": "Ремень генератора",
                "description": "Заменить ремень",
                "probability": 0.59,
                "parts_count": 2,
            },
        ],
        "result_summary": "Подвеска, ремень генератора",
    }


@app.get("/api/v1/diagnose/history")
def diagnosis_history(request: Request):
    require_auth(request)
    _init_cars()  # ensure cars are initialized
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    history_items = [
        {
            "diagnosis_id": "diag-1", "query": "Стучит подвеска",
            "car_id": cars[0]["car_id"],
            "date": "2026-11-05", "confidence": 0.72,
        },
        {
            "diagnosis_id": "diag-2", "query": "Не включается кондиционер",
            "car_id": cars[1]["car_id"],
            "date": "2026-10-28", "confidence": 0.89,
        },
    ]
    return paginate(history_items, page, page_size)


@app.post("/api/v1/diagnose/stream")
async def stream_diagnosis(request: Request):
    require_auth(request)
    body = await request.json()
    car_id = body.get("car_id")
    query = body.get("query", "")
    symptom_tags = body.get("symptom_tags", [])
    location_tags = body.get("location_tags", [])
    # Validate inputs
    if not car_id:
        raise HTTPException(status_code=400, detail="car_id is required")

    # Log received tags (mock)
    print(f"[stream_diagnosis] car_id='{car_id}', query='{query}'")
    if symptom_tags:
        print(f"[stream_diagnosis] symptom_tags: {symptom_tags}")
    if location_tags:
        print(f"[stream_diagnosis] location_tags: {location_tags}")

    async def event_stream():
        # Build final diagnosis event — causes as array (not string!)
        stages = [
            {"type": "analyzing", "stage": "Анализирую симптомы...", "progress": 0.25},
            {"type": "searching", "stage": "Ищу по базе знаний...", "progress": 0.50},
            {"type": "matching", "stage": "Сопоставляю с каталогом запчастей...", "progress": 0.75},
            {"type": "complete", "stage": "Диагностика завершена", "progress": 1.0,
             "diagnosis": json.dumps({
                 "causes": [
                     {"name": "Амортизаторы", "description": "Проверить амортизаторы и сайлентблоки", "probability": 0.72, "parts_count": 4},
                     {"name": "Колодки тормозные", "description": "Заменить колодки передние", "probability": 0.59, "parts_count": 2},
                 ],
                 "confidence": 0.72,
                 "result_summary": "Амортизаторы + колодки",
                 "needs_stc": True,
             }, ensure_ascii=False)},
        ]
        for i, stage in enumerate(stages):
            yield f"data: {json.dumps(stage, ensure_ascii=False)}\n\n"
            if i < len(stages) - 1:
                await asyncio.sleep(0.3)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# ── Parts ────────────────────────────────────────────────────────


@app.get("/api/v1/parts/search")
def search_parts(request: Request):
    require_auth(request)
    query = request.query_params.get("query", "")
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    parts_items = [
        {"part_id": "p1", "name": "Амортизатор Kayaba", "article": "KBL-339172", "price": 4890, "compatibility": 95},
        {"part_id": "p2", "name": "Амортизатор SACHS", "article": "313-178", "price": 5150, "compatibility": 92},
    ]
    return paginate(parts_items, page, page_size)


@app.get("/api/v1/parts/{part_id}")
def get_part(part_id: str, request: Request):
    require_auth(request)
    return {"part_id": part_id, "name": "Амортизатор Kayaba", "article": "KBL-339172", "price": 4890}


# ── R-09: Part Analogs ───────────────────────────────────────────


@app.get("/api/v1/parts/{part_id}/analogs")
def get_part_analogs(part_id: str, request: Request):
    """R-09: Return list of similar parts from the same category."""
    require_auth(request)
    limit = int(request.query_params.get("limit", "5"))

    # Find the requested part in catalog
    target = None
    for p in _parts_catalog:
        if p["part_id"] == part_id:
            target = p
            break
    if not target:
        raise HTTPException(status_code=404, detail="Part not found")

    # Find analogs: same category, different part_id
    analogs = [
        {"part_id": p["part_id"], "name": p["name"], "article": p["article"],
         "price": p["price"], "compatibility": max(70, 100 - abs(id(p) - id(target)) % 30)}
        for p in _parts_catalog
        if p["category"] == target["category"] and p["part_id"] != part_id
    ][:limit]

    return analogs


# ── TechCards ────────────────────────────────────────────────────


@app.get("/api/v1/techcards/history")
def techcards_history(request: Request):
    require_auth(request)
    _init_cars()  # ensure cars are initialized
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    tc_items = [
        {
            "techcard_id": "tc-1", "title": "Техкарта: Стучит подвеска",
            "car_id": cars[0]["car_id"],
            "date": "2026-11-05", "status": "ready",
        },
    ]
    return paginate(tc_items, page, page_size)


# ── R-04: TechCard Regenerate API ────────────────────────────────


@app.post("/api/v1/techcards/regenerate")
async def regenerate_techcard(request: Request):
    """R-04: Trigger techcard regeneration, returns immediate generating status."""
    require_auth(request)
    body = await request.json()
    techcard_id = body.get("techcard_id")
    car_id = body.get("car_id")
    diagnosis_id = body.get("diagnosis_id")

    if not techcard_id:
        raise HTTPException(status_code=400, detail="techcard_id is required")

    version = len([t for t in techcard_progress if t.startswith(f"{techcard_id}-")]) + 1
    new_key = f"{techcard_id}-v{version}"

    techcard_progress[new_key] = {
        "techcard_id": techcard_id,
        "version": version,
        "status": "generating",
        "progress": 0,
        "car_id": car_id or "",
        "diagnosis_id": diagnosis_id or "",
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }

    # Simulate progress cycling
    asyncio.create_task(_cycle_progress(new_key))

    return {
        "techcard_id": techcard_id,
        "version": version,
        "status": "generating",
    }


@app.get("/api/v1/techcards/{techcard_id}/status")
def get_techcard_status(techcard_id: str, request: Request):
    """R-04: Return regeneration status with cycling progress."""
    require_auth(request)

    # Look for the latest progress entry for this techcard_id
    matching = {k: v for k, v in techcard_progress.items() if k.startswith(f"{techcard_id}-")}
    if not matching:
        # If not in progress, return ready status
        return {
            "techcard_id": techcard_id,
            "status": "ready",
            "progress": 100,
        }

    # Return the most recent version's progress
    latest_key = max(matching.keys())
    state = matching[latest_key]
    return {
        "status": state["status"],
        "progress": state["progress"],
    }


async def _cycle_progress(key: str) -> None:
    """Simulate regeneration progress: 30 → 60 → 85 → 100."""
    for progress in [30, 60, 85, 100]:
        await asyncio.sleep(0.5)
        if key in techcard_progress:
            techcard_progress[key]["progress"] = progress
            if progress == 100:
                techcard_progress[key]["status"] = "ready"


# ── R-03: Cart API ───────────────────────────────────────────────


@app.get("/api/v1/carts/me/items")
def get_cart_items(request: Request):
    """R-03: Return cart items for the authenticated user."""
    user = require_auth(request)
    user_id = "user-1"  # derive from session
    if user_id not in carts:
        carts[user_id] = []
    return carts[user_id]


@app.post("/api/v1/carts/items")
async def add_cart_item(request: Request):
    """R-03: Add an item to the cart."""
    user = require_auth(request)
    body = await request.json()
    user_id = "user-1"

    if user_id not in carts:
        carts[user_id] = []

    part_id = body.get("part_id")
    name = body.get("name")
    price = body.get("price")
    qty = body.get("qty", 1)

    if not part_id or not name or price is None:
        raise HTTPException(status_code=400, detail="part_id, name, and price are required")
    if not isinstance(qty, int) or qty < 1 or qty > 99:
        raise HTTPException(status_code=400, detail="qty must be an integer between 1 and 99")

    item = {
        "item_id": str(uuid.uuid4()),
        "part_id": part_id,
        "name": name,
        "price": price,
        "qty": qty,
        "added_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    carts[user_id].append(item)
    return item


@app.patch("/api/v1/carts/items/{item_id}")
async def update_cart_item(item_id: str, request: Request):
    """R-03: Update item quantity in cart."""
    user = require_auth(request)
    user_id = "user-1"

    if user_id not in carts:
        raise HTTPException(status_code=404, detail="Cart not found")

    body = await request.json()
    qty = body.get("qty")

    if qty is None:
        raise HTTPException(status_code=400, detail="qty is required")
    if not isinstance(qty, int) or qty < 1 or qty > 99:
        raise HTTPException(status_code=400, detail="qty must be an integer between 1 and 99")

    for item in carts[user_id]:
        if item["item_id"] == item_id:
            item["qty"] = qty
            return item

    raise HTTPException(status_code=404, detail="Cart item not found")


@app.delete("/api/v1/carts/items/{item_id}")
def delete_cart_item(item_id: str, request: Request):
    """R-03: Remove an item from the cart."""
    user = require_auth(request)
    user_id = "user-1"

    if user_id not in carts:
        raise HTTPException(status_code=404, detail="Cart not found")

    cart = carts[user_id]
    original_len = len(cart)
    carts[user_id] = [item for item in cart if item["item_id"] != item_id]

    if len(carts[user_id]) == original_len:
        raise HTTPException(status_code=404, detail="Cart item not found")

    return {"ok": True}


# ── Collections ──────────────────────────────────────────────────


@app.get("/api/v1/collections")
def list_collections(request: Request):
    require_auth(request)
    _init_cars()  # ensure cars are initialized for collections_list()
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    coll_items = collections_list()
    return paginate(coll_items, page, page_size)


@app.post("/api/v1/collections")
async def create_collection(request: Request):
    require_auth(request)
    body = await request.json()
    return {"collection_id": str(uuid.uuid4()), **body}


# ── R-05: Collection Detail ──────────────────────────────────────


@app.get("/api/v1/collections/{collection_id}")
def get_collection_detail(collection_id: str, request: Request):
    """R-05: Return full collection detail with items and total_price."""
    require_auth(request)

    # Check if soft-deleted
    if collection_id in deleted_collections:
        raise HTTPException(status_code=404, detail="Collection not found (deleted)")

    for coll in collections_list():
        if coll["collection_id"] == collection_id:
            return coll

    raise HTTPException(status_code=404, detail="Collection not found")


# ── R-06: Collection Delete/Restore (soft-delete + restore) ──────


@app.delete("/api/v1/collections/{collection_id}")
def delete_collection(collection_id: str, request: Request):
    """R-06: Soft-delete a collection with 5-second undo window."""
    require_auth(request)

    # Check if already deleted
    if collection_id in deleted_collections:
        deleted = deleted_collections[collection_id]
        remaining = max(0, int(deleted["expires_at"] - _now_ts()))
        return {"ok": True, "undo": True, "expires_in": remaining}

    # Check if exists in active collections
    exists = any(c["collection_id"] == collection_id for c in collections_list())
    if not exists:
        raise HTTPException(status_code=404, detail="Collection not found")

    # Soft-delete with 5-second expiry
    now = _now_ts()
    deleted_collections[collection_id] = {
        "collection_id": collection_id,
        "deleted_at": now,
        "expires_at": now + 5,
    }
    return {"ok": True, "undo": True, "expires_in": 5}


@app.post("/api/v1/collections/{collection_id}/restore")
def restore_collection(collection_id: str, request: Request):
    """R-06: Restore a soft-deleted collection."""
    require_auth(request)
    deleted = deleted_collections.pop(collection_id, None)
    if not deleted:
        raise HTTPException(status_code=404, detail="Collection not found or not deleted")
    return {"ok": True}


# ── R-07: Billing History ────────────────────────────────────────


@app.get("/api/v1/billing/history")
def billing_history(request: Request):
    """R-07: Return paginated payment history."""
    require_auth(request)
    page = int(request.query_params.get("page", "1"))
    page_size = int(request.query_params.get("page_size", "50"))
    return paginate(billing_payments, page, page_size)


@app.post("/api/v1/billing/payment")
async def create_payment(request: Request):
    """R-07: Idempotent payment creation."""
    require_auth(request)
    body = await request.json()
    amount = body.get("amount")
    method = body.get("method")
    idempotency_key = body.get("idempotency_key")

    if amount is None or not method:
        raise HTTPException(status_code=400, detail="amount and method are required")

    # Idempotency check
    if idempotency_key:
        for payment in billing_payments:
            if payment.get("idempotency_key") == idempotency_key:
                return payment

    payment = {
        "payment_id": f"pay-{len(billing_payments) + 1:03d}",
        "amount": amount,
        "method": method,
        "status": "success",
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "idempotency_key": idempotency_key or str(uuid.uuid4()),
    }
    billing_payments.append(payment)
    return {"payment_id": payment["payment_id"], "status": "success"}


# ── R-08: Car PUT ────────────────────────────────────────────────


@app.put("/api/v1/cars/{car_id}")
async def update_car(car_id: str, request: Request):
    """R-08: Update car details. Returns updated car object."""
    require_auth(request)
    _init_cars()  # ensure cars are initialized
    body = await request.json()

    allowed_fields = {"make", "model", "year", "color", "plate", "mileage"}
    updates = {k: v for k, v in body.items() if k in allowed_fields}

    if not updates:
        raise HTTPException(status_code=400, detail="No valid fields to update")

    for car in cars:
        if car["car_id"] == car_id:
            car.update(updates)
            return car

    raise HTTPException(status_code=404, detail="Car not found")


# ── R-10: User Profile Update ────────────────────────────────────


@app.put("/api/v1/users/me")
async def update_user_profile(request: Request):
    """R-10: Update authenticated user's profile."""
    require_auth(request)
    body = await request.json()

    display_name = body.get("display_name")
    if display_name is None:
        raise HTTPException(status_code=400, detail="display_name is required")

    user_id = "user-1"
    if user_id not in user_profiles:
        raise HTTPException(status_code=404, detail="User profile not found")

    user_profiles[user_id]["display_name"] = display_name
    return user_profiles[user_id]


# ── Static File Serving (catch-all, defined last) ─────────────────

STATIC_DIR = Path(__file__).parent.parent / "web"


@app.get("/")
async def serve_root():
    """Serve index.html at root path"""
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index), headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    raise HTTPException(status_code=404, detail="index.html not found")


@app.get("/{full_path:path}")
async def serve_static(full_path: str):
    """Catch-all route to serve static files from src/web/"""
    file_path = STATIC_DIR / full_path
    # Security: prevent path traversal
    resolved = file_path.resolve()
    if not str(resolved).startswith(str(STATIC_DIR.resolve())):
        raise HTTPException(status_code=403, detail="Access denied")
    if resolved.is_file():
        # No cache for development JS files
        cache_control = "no-cache, no-store, must-revalidate" if resolved.suffix == ".js" else "max-age=3600"
        return FileResponse(str(resolved), headers={"Cache-Control": cache_control})
    # Fallback to index.html for SPA routing
    index = STATIC_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    raise HTTPException(status_code=404, detail=f"File not found: {full_path}")


if __name__ == "__main__":
    import uvicorn
    print(f"[Dev Server] Starting on port 8000...")
    print(f"[Dev Server] Serving static files from: {STATIC_DIR}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
