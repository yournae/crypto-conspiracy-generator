from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.database import Conspiracy, Evidence, Prediction


def create_conspiracy(db: Session, data: dict) -> Conspiracy:
    """Create a conspiracy theory"""
    keywords = data["keywords"]
    if isinstance(keywords, list):
        keywords = ",".join(keywords)
    db_conspiracy = Conspiracy(
        title=data["title"],
        theory=data["theory"],
        category=data["category"],
        confidence=data["confidence"],
        keywords=keywords,
    )
    db.add(db_conspiracy)
    db.commit()
    db.refresh(db_conspiracy)
    return db_conspiracy


def get_conspiracy(db: Session, conspiracy_id: int) -> Optional[Conspiracy]:
    """Get a conspiracy by ID"""
    return db.query(Conspiracy).filter(Conspiracy.id == conspiracy_id).first()


def get_all_conspiracies(
    db: Session, skip: int = 0, limit: int = 100
) -> list[Conspiracy]:
    """Get all conspiracies"""
    return db.query(Conspiracy).offset(skip).limit(limit).all()


def get_conspiracies_by_category(
    db: Session, category: str
) -> list[Conspiracy]:
    """Get conspiracies by category"""
    return db.query(Conspiracy).filter(Conspiracy.category == category).all()


def create_prediction(
    db: Session, conspiracy_id: int, data: dict
) -> Prediction:
    """Create a prediction"""
    db_prediction = Prediction(
        conspiracy_id=conspiracy_id,
        prediction=data["prediction"],
        target_date=data["target_date"],
    )
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction


def get_prediction(db: Session, prediction_id: int) -> Optional[Prediction]:
    """Get a prediction by ID"""
    return db.query(Prediction).filter(Prediction.id == prediction_id).first()


def get_predictions_by_conspiracy(
    db: Session, conspiracy_id: int
) -> list[Prediction]:
    """Get all predictions for a conspiracy"""
    return (
        db.query(Prediction)
        .filter(Prediction.conspiracy_id == conspiracy_id)
        .all()
    )


def get_pending_predictions(db: Session) -> list[Prediction]:
    """Get all pending predictions"""
    return db.query(Prediction).filter(Prediction.outcome.is_(None)).all()


def resolve_prediction(
    db: Session, prediction_id: int, outcome: str, accuracy_score: float
) -> Optional[Prediction]:
    """Resolve a prediction with outcome"""
    db_prediction = (
        db.query(Prediction).filter(Prediction.id == prediction_id).first()
    )
    if not db_prediction:
        return None

    db_prediction.outcome = outcome
    db_prediction.accuracy_score = accuracy_score
    db_prediction.resolved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction


def create_evidence(
    db: Session, conspiracy_id: int, data: dict
) -> Evidence:
    """Create evidence"""
    db_evidence = Evidence(
        conspiracy_id=conspiracy_id,
        source=data["source"],
        description=data["description"],
        strength=data["strength"],
    )
    db.add(db_evidence)
    db.commit()
    db.refresh(db_evidence)
    return db_evidence


def get_evidence_by_conspiracy(
    db: Session, conspiracy_id: int
) -> list[Evidence]:
    """Get all evidence for a conspiracy"""
    return (
        db.query(Evidence)
        .filter(Evidence.conspiracy_id == conspiracy_id)
        .all()
    )


def get_top_conspiracies(db: Session, limit: int = 10) -> list[Conspiracy]:
    """Get top conspiracies by confidence"""
    return (
        db.query(Conspiracy)
        .order_by(Conspiracy.confidence.desc())
        .limit(limit)
        .all()
    )


def get_conspiracy_stats(db: Session) -> dict:
    """Get conspiracy statistics"""
    total = db.query(Conspiracy).count()

    categories = [
        "satoshi", "illuminati", "aliens", "time-travel",
        "simulation", "government", "ai-takeover", "quantum",
    ]
    by_category = {}
    for cat in categories:
        count = (
            db.query(Conspiracy).filter(Conspiracy.category == cat).count()
        )
        by_category[cat] = count

    total_predictions = db.query(Prediction).count()
    pending = db.query(Prediction).filter(Prediction.outcome.is_(None)).count()

    return {
        "total_conspiracies": total,
        "by_category": by_category,
        "total_predictions": total_predictions,
        "pending_predictions": pending,
        "resolved_predictions": total_predictions - pending,
    }
