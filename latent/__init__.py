"""Latent — Multi-Dimensional Sentiment & Stance Engine."""

from latent.backend import EngineBackend, LexiconBaselineBackend, OllamaBackend, create_backend
from latent.engine import LatentEngine
from latent.schemas import (
    AnalysisRequest,
    AnalysisResult,
    ArousalRagePrediction,
    BatchAnalysisRequest,
    BatchAnalysisResponse,
    CalibrationMeta,
    SarcasmPrediction,
    StancePrediction,
    SubstancePrediction,
    ValencePrediction,
)

__all__ = [
    "AnalysisRequest",
    "AnalysisResult",
    "ArousalRagePrediction",
    "BatchAnalysisRequest",
    "BatchAnalysisResponse",
    "CalibrationMeta",
    "EngineBackend",
    "LatentEngine",
    "LexiconBaselineBackend",
    "OllamaBackend",
    "SarcasmPrediction",
    "StancePrediction",
    "SubstancePrediction",
    "ValencePrediction",
    "create_backend",
]
