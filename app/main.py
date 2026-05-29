from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from app.database import get_db, init_db, Prediction
from app.schemas import (
    ConspiracyCreate, ConspiracyResponse, ConspiracyWithDetails,
    PredictionCreate, PredictionResponse,
    EvidenceCreate, EvidenceResponse,
    GeneratedConspiracy
)
from app import crud
from app.agent import generate_conspiracy, analyze_prediction_accuracy
from typing import List


VALID_CATEGORIES = [
    "satoshi", "illuminati", "aliens", "time-travel",
    "simulation", "government", "ai-takeover", "quantum"
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    yield
    # Shutdown


app = FastAPI(
    title="Crypto Conspiracy Theory Generator",
    version="0.1.0",
    description="AI-powered conspiracy theory generator with prediction tracking",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Crypto Conspiracy Theory Generator API",
        "version": "0.1.0",
        "endpoints": {
            "POST /conspiracies/generate": "Generate a new conspiracy theory",
            "GET /conspiracies": "List all conspiracies",
            "GET /conspiracies/{id}": "Get conspiracy details",
            "GET /conspiracies/category/{category}": "Get conspiracies by category",
            "POST /conspiracies/{id}/predictions": "Add prediction to conspiracy",
            "GET /conspiracies/{id}/predictions": "Get predictions for conspiracy",
            "PATCH /predictions/{id}/resolve": "Resolve a prediction",
            "POST /conspiracies/{id}/evidence": "Add evidence to conspiracy",
            "GET /stats": "Get conspiracy statistics",
            "GET /health": "Health check"
        }
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/conspiracies/generate", response_model=GeneratedConspiracy)
def generate_conspiracy_endpoint(
    request: ConspiracyCreate,
    db: Session = Depends(get_db)
):
    """Generate a new conspiracy theory using AI"""

    if request.category and request.category not in VALID_CATEGORIES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category. Choose from: {VALID_CATEGORIES}"
        )

    # Generate using AI
    generated = generate_conspiracy(
        prompt=request.prompt,
        category=request.category
    )

    # Save to database
    db_conspiracy = crud.create_conspiracy(db, generated)

    # Add predictions
    for pred_data in generated.get("predictions", []):
        crud.create_prediction(db, db_conspiracy.id, pred_data)

    # Add evidence
    for evid_data in generated.get("evidence", []):
        crud.create_evidence(db, db_conspiracy.id, evid_data)

    return generated


@app.get("/conspiracies", response_model=List[ConspiracyResponse])
def list_conspiracies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all conspiracies"""
    conspiracies = crud.get_all_conspiracies(db, skip, limit)
    return conspiracies


@app.get("/conspiracies/{conspiracy_id}", response_model=ConspiracyWithDetails)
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
        evidence=evidence
    )


@app.get("/conspiracies/category/{category}", response_model=List[ConspiracyResponse])
def get_by_category(category: str, db: Session = Depends(get_db)):
    """Get conspiracies by category"""
    conspiracies = crud.get_conspiracies_by_category(db, category)
    return conspiracies


@app.post("/conspiracies/{conspiracy_id}/predictions", response_model=PredictionResponse)
def add_prediction(
    conspiracy_id: int,
    request: PredictionCreate,
    db: Session = Depends(get_db)
):
    """Add a prediction to a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    prediction = crud.create_prediction(db, conspiracy_id, request.model_dump())
    return prediction


@app.get("/conspiracies/{conspiracy_id}/predictions", response_model=List[PredictionResponse])
def get_predictions(conspiracy_id: int, db: Session = Depends(get_db)):
    """Get all predictions for a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    predictions = crud.get_predictions_by_conspiracy(db, conspiracy_id)
    return predictions


@app.get("/predictions/pending", response_model=List[PredictionResponse])
def get_pending_predictions(db: Session = Depends(get_db)):
    """Get all pending predictions"""
    predictions = crud.get_pending_predictions(db)
    return predictions


@app.patch("/predictions/{prediction_id}/resolve", response_model=PredictionResponse)
def resolve_prediction(
    prediction_id: int,
    outcome: str,
    db: Session = Depends(get_db)
):
    """Resolve a prediction with outcome"""
    prediction = crud.get_prediction(db, prediction_id)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")

    # Analyze accuracy
    accuracy = analyze_prediction_accuracy(prediction.prediction, outcome)

    resolved = crud.resolve_prediction(db, prediction_id, outcome, accuracy)
    return resolved


@app.post("/conspiracies/{conspiracy_id}/evidence", response_model=EvidenceResponse)
def add_evidence(
    conspiracy_id: int,
    request: EvidenceCreate,
    db: Session = Depends(get_db)
):
    """Add evidence to a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    evidence = crud.create_evidence(db, conspiracy_id, request.model_dump())
    return evidence


@app.get("/conspiracies/{conspiracy_id}/evidence", response_model=List[EvidenceResponse])
def get_evidence(conspiracy_id: int, db: Session = Depends(get_db)):
    """Get all evidence for a conspiracy"""
    conspiracy = crud.get_conspiracy(db, conspiracy_id)
    if not conspiracy:
        raise HTTPException(status_code=404, detail="Conspiracy not found")

    evidence = crud.get_evidence_by_conspiracy(db, conspiracy_id)
    return evidence


@app.get("/top-conspiracies", response_model=List[ConspiracyResponse])
def get_top_conspiracies(limit: int = 10, db: Session = Depends(get_db)):
    """Get top conspiracies by confidence"""
    conspiracies = crud.get_top_conspiracies(db, limit)
    return conspiracies


@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get conspiracy statistics"""
    stats = crud.get_conspiracy_stats(db)
    return stats
