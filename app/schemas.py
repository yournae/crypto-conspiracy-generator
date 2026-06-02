from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ConspiracyBase(BaseModel):
    title: str
    theory: str
    category: str
    confidence: float = 0.5
    keywords: str


class ConspiracyCreate(BaseModel):
    prompt: Optional[str] = Field(default=None, max_length=2000)
    category: Optional[str] = Field(default=None, max_length=50)


class ConspiracyResponse(ConspiracyBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PredictionBase(BaseModel):
    prediction: str = Field(max_length=5000)
    target_date: str = Field(max_length=50)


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
    source: str = Field(max_length=100)
    description: str = Field(max_length=5000)
    strength: float = 0.5


class EvidenceCreate(EvidenceBase):
    pass


class EvidenceResponse(EvidenceBase):
    id: int
    conspiracy_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ConspiracyWithDetails(ConspiracyResponse):
    predictions: list[PredictionResponse] = []
    evidence: list[EvidenceResponse] = []


class GeneratedConspiracy(BaseModel):
    title: str
    theory: str
    category: str
    confidence: float
    keywords: list[str]
    predictions: list[dict]
    evidence: list[dict]
