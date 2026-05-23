from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class ConspiracyBase(BaseModel):
    title: str
    theory: str
    category: str
    confidence: float = 0.5
    keywords: str


class ConspiracyCreate(BaseModel):
    prompt: Optional[str] = None
    category: Optional[str] = None


class ConspiracyResponse(ConspiracyBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PredictionBase(BaseModel):
    prediction: str
    target_date: str


class PredictionCreate(PredictionBase):
    pass


class PredictionResponse(PredictionBase):
    id: int
    conspiracy_id: int
    outcome: Optional[str] = None
    accuracy_score: Optional[float] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class EvidenceBase(BaseModel):
    source: str
    description: str
    strength: float = 0.5


class EvidenceCreate(EvidenceBase):
    pass


class EvidenceResponse(EvidenceBase):
    id: int
    conspiracy_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ConspiracyWithDetails(ConspiracyResponse):
    predictions: List[PredictionResponse] = []
    evidence: List[EvidenceResponse] = []


class GeneratedConspiracy(BaseModel):
    title: str
    theory: str
    category: str
    confidence: float
    keywords: List[str]
    predictions: List[dict]
    evidence: List[dict]
