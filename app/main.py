import time
from collections import defaultdict
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app import crud
from app.agent import analyze_prediction_accuracy, generate_conspiracy
from app.auth import require_api_key
from app.database import get_db, init_db
from app.schemas import (
    ConspiracyCreate,
    ConspiracyResponse,
    ConspiracyWithDetails,
    EvidenceCreate,
    EvidenceResponse,
    GeneratedConspiracy,
    PredictionCreate,
    PredictionResponse,
)

VALID_CATEGORIES = [
    "satoshi", "illuminati", "aliens", "time-travel",
    "simulation", "government", "ai-takeover", "quantum",
]

MAX_PAGINATION_LIMIT = 100

# Simple in-memory rate limiter
_rate_limit_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX = 60  # requests per window


def _check_rate_limit(client_ip: str):
    now = time.time()
    window = _rate_limit_store[client_ip]
    # Remove expired entries
    _rate_limit_store[client_ip] = [
        t for t in window if now - t < RATE_LIMIT_WINDOW
    ]
    if len(_rate_limit_store[client_ip]) >= RATE_LIMIT_MAX:
        raise HTTPException(
            status_code=429, detail="Rate limit exceeded. Try again later."
        )
    _rate_limit_store[client_ip].append(now)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Crypto Conspiracy Theory Generator",
    version="0.2.0",
    description="AI-powered conspiracy theory generator with prediction tracking",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    # Rate limiting
    client_ip = request.client.host if request.client else "unknown"
    if not request.url.path.startswith("/health"):
        _check_rate_limit(client_ip)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/")
def root():
    return {
        "message": "Crypto Conspiracy Theory Generator API",
        "version": "0.2.0",
        "endpoints": {
            "POST /conspiracies/generate": "Generate a new conspiracy theory",
            "GET /conspiracies": "List all conspiracies",
            "GET /conspiracies/{id}": "Get conspiracy details",
            "GET /conspiracies/category/{category}": "Get by category",
            "POST /conspiracies/{id}/predictions": "Add prediction",
            "GET /conspiracies/{id}/predictions": "Get predictions",
            "PATCH /predictions/{id}/resolve": "Resolve a prediction",
            "POST /conspiracies/{id}/evidence": "Add evidence",
            "GET /conspiracies/{id}/evidence": "Get evidence",
            "GET /stats": "Get conspiracy statistics",
            "GET /health": "Health check",
        },
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/conspiracies/generate", response_model=GeneratedConspiracy)
def generate_conspiracy_endpoint(
    request: ConspiracyCreate,
    db: Session = Depends(get_db),
    _auth: bool = Depends(require_api_key),
):
    """Generate a new conspiracy theory using AI"""
    if request.category and request.category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Choose from: {VALID_CATEGORIES}",
        )

    generated = generate_conspiracy(
        prompt=request.prompt,
        category=request.category,
    )

    db_conspiracy = crud.create_conspiracy(db, generated)

    for pred_data in generated.get("predictions", []):
        crud.create_prediction(db, db_conspiracy.id, pred_data)

    for evid_data in generated.get("evidence", []):
        crud.create_evidence(db, db_conspiracy.id, evid_data)

    return generated


@app.get("/conspiracies", response_model=list[ConspiracyResponse])
def list_conspiracies(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=MAX_PAGINATION_LIMIT),
    db: Session = Depends(get_db),
):
    """List all conspiracies"""
    return crud.get_all_conspiracies(db, skip, limit)


@app.get(
    "/conspiracies/{conspiracy_id}",
    response_model=ConspiracyWithDetails,
)
def get_conspiracy(conspiracy_id: int, db: Session = Depends(get_db)):
    """Get conspiracy details with predictions and evidence"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    predictions = crud.get_predictions_by_conspiracy(db, conspiracy_id)
    evidence = crud.get_evidence_by_conspiracy(db, conspiracy_id)

    return ConspiracyWithDetails(
        id=conspiracy.id,
        title=conspiracy.title,
        theory=conspiracy.theory,
        category=conspiracy.category,
        confidence=conspiracy.confidence,
        keywords=conspiracy.keywords,
        created_at=conspiracy.created_at,
        updated_at=conspiracy.updated_at,
        predictions=predictions,
        evidence=evidence,
    )


@app.get(
    "/conspiracies/category/{category}",
    response_model=list[ConspiracyResponse],
)
def get_by_category(category: str, db: Session = Depends(get_db)):
    """Get conspiracies by category"""
    return crud.get_conspiracies_by_category(db, category)


@app.post(
    "/conspiracies/{conspiracy_id}/predictions",
    response_model=PredictionResponse,
)
def add_prediction(
    conspiracy_id: int,
    request: PredictionCreate,
    db: Session = Depends(get_db),
    _auth: bool = Depends(require_api_key),
):
    """Add a prediction to a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    return crud.create_prediction(db, conspiracy_id, request.model_dump())


@app.get(
    "/conspiracies/{conspiracy_id}/predictions",
    response_model=list[PredictionResponse],
)
def get_predictions(conspiracy_id: int, db: Session = Depends(get_db)):
    """Get all predictions for a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    return crud.get_predictions_by_conspiracy(db, conspiracy_id)


@app.get("/predictions/pending", response_model=list[PredictionResponse])
def get_pending_predictions(db: Session = Depends(get_db)):
    """Get all pending predictions"""
    return crud.get_pending_predictions(db)


@app.patch(
    "/predictions/{prediction_id}/resolve",
    response_model=PredictionResponse,
)
def resolve_prediction(
    prediction_id: int,
    outcome: str = Query(max_length=5000),
    db: Session = Depends(get_db),
    _auth: bool = Depends(require_api_key),
):
    """Resolve a prediction with outcome"""
    prediction = crud.get_prediction(db, prediction_id)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")

    accuracy = analyze_prediction_accuracy(prediction.prediction, outcome)
    return crud.resolve_prediction(db, prediction_id, outcome, accuracy)


@app.post(
    "/conspiracies/{conspiracy_id}/evidence",
    response_model=EvidenceResponse,
)
def add_evidence(
    conspiracy_id: int,
    request: EvidenceCreate,
    db: Session = Depends(get_db),
    _auth: bool = Depends(require_api_key),
):
    """Add evidence to a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    return crud.create_evidence(db, conspiracy_id, request.model_dump())


@app.get(
    "/conspiracies/{conspiracy_id}/evidence",
    response_model=list[EvidenceResponse],
)
def get_evidence(conspiracy_id: int, db: Session = Depends(get_db)):
    """Get all evidence for a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    return crud.get_evidence_by_conspiracy(db, conspiracy_id)


@app.get("/top-conspiracies", response_model=list[ConspiracyResponse])
def get_top_conspiracies(
    limit: int = Query(10, ge=1, le=MAX_PAGINATION_LIMIT),
    db: Session = Depends(get_db),
):
    """Get top conspiracies by confidence"""
    return crud.get_top_conspiracies(db, limit)


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get conspiracy statistics"""
    return crud.get_conspiracy_stats(db)
