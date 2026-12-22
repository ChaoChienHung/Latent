"""Local FastAPI HTTP service for Latent v1.0 inference."""

from __future__ import annotations

from fastapi import FastAPI

from latent.backend import EngineBackend, LexiconBaselineBackend
from latent.schemas import (
    AnalysisRequest,
    AnalysisResult,
    BatchAnalysisRequest,
    BatchAnalysisResponse,
)


def create_app(backend: EngineBackend | None = None) -> FastAPI:
    """Build the FastAPI application bound to the supplied backend."""
    active_backend: EngineBackend = backend or LexiconBaselineBackend()
    application = FastAPI(
        title="Latent Sentiment & Stance Engine",
        version="0.1.0",
    )

    @application.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "model_id": active_backend.model_id,
            "schema_version": "1.0",
        }

    @application.post("/v1/analyze", response_model=AnalysisResult)
    def analyze_endpoint(request: AnalysisRequest) -> AnalysisResult:
        return active_backend.analyze(request)

    @application.post("/v1/analyze/batch", response_model=BatchAnalysisResponse)
    def analyze_batch_endpoint(request: BatchAnalysisRequest) -> BatchAnalysisResponse:
        return BatchAnalysisResponse(results=active_backend.analyze_batch(request.items))

    return application


app = create_app()
