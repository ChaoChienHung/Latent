"""Authoritative Pydantic v2 schemas for Latent v1.0 sentiment & stance inference."""

from __future__ import annotations

from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


def clamp(value: float, low: float, high: float) -> float:
    """Clamp numeric prediction values into their valid contract bounds."""
    return max(low, min(high, float(value)))


def _default_request_id() -> str:
    return f"req_{uuid4().hex[:12]}"


class AnalysisRequest(BaseModel):
    """Single-item inference request matching sentiment-stance-engine-spec v1."""

    id: str = Field(default_factory=_default_request_id)
    text: str
    lang: str = "auto"
    target: str | None = None
    context: str | None = None
    mode: Literal["realtime", "batch"] = "realtime"

    @field_validator("text")
    @classmethod
    def _validate_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("text must be a non-empty string")
        return cleaned

    @field_validator("target", "context", mode="before")
    @classmethod
    def _normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = str(value).strip()
        return cleaned or None

    @field_validator("lang", mode="before")
    @classmethod
    def _normalize_lang(cls, value: str | None) -> str:
        cleaned = str(value or "auto").strip()
        return cleaned or "auto"


class BatchAnalysisRequest(BaseModel):
    """Batch inference request containing at least one item."""

    items: list[AnalysisRequest] = Field(min_length=1)


class StancePrediction(BaseModel):
    """Target-aware stance prediction."""

    target: str | None = None
    label: Literal["support", "oppose", "neutral", "unrelated"]
    score: float = Field(ge=-1.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)


class ValencePrediction(BaseModel):
    """Affective polarity independent of target stance."""

    label: Literal["positive", "neutral", "negative"]
    score: float = Field(ge=-1.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)


class ArousalRagePrediction(BaseModel):
    """Emotional arousal, rage-bait intensity, and toxicity estimates."""

    label: Literal["calm", "heated", "rage_bait"]
    rage_bait_score: float = Field(ge=0.0, le=1.0)
    toxicity_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)


class SubstancePrediction(BaseModel):
    """Informational substance score and extracted aspect tags."""

    label: Literal["informative", "conversational", "low_value"]
    score: float = Field(ge=0.0, le=1.0)
    aspects: list[str] = Field(default_factory=list)


class SarcasmPrediction(BaseModel):
    """Irony/sarcasm detection and whether inversion was applied downstream."""

    is_sarcastic: bool
    confidence: float = Field(ge=0.0, le=1.0)
    inversion_applied: bool


class CalibrationMeta(BaseModel):
    """Metadata describing probability calibration state."""

    calibrated: bool
    method: str


class AnalysisResult(BaseModel):
    """Unified schema_version='1.0' inference output."""

    schema_version: Literal["1.0"] = "1.0"
    id: str
    lang_detected: str
    stance: StancePrediction
    valence: ValencePrediction
    arousal_rage: ArousalRagePrediction
    substance: SubstancePrediction
    sarcasm: SarcasmPrediction
    calibration: CalibrationMeta
    model_id: str
    latency_ms: float = Field(ge=0.0)


class BatchAnalysisResponse(BaseModel):
    """Batch inference response wrapper."""

    results: list[AnalysisResult]
