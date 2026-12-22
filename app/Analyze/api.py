"""Local FastAPI HTTP service for Latent v1.0 inference."""

from __future__ import annotations

from fastapi import FastAPI

from app.Analyze.engine import LatentEngine
from app.core.schemas import (
    AnalysisRequest,
    AnalysisResult,
    BatchAnalysisRequest,
    BatchAnalysisResponse,
)


def create_app() -> FastAPI:
    """Build the FastAPI application around the pipeline in use."""
    engine = LatentEngine()
    application = FastAPI(
        title="Latent Sentiment & Stance Engine",
        version="0.1.0",
    )

    @application.get("/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "model_id": engine.model_id,
            "schema_version": "1.0",
        }

    @application.post("/v1/analyze", response_model=AnalysisResult)
    def analyze_endpoint(request: AnalysisRequest) -> AnalysisResult:
        return engine.analyze_request(request)

    @application.post("/v1/analyze/batch", response_model=BatchAnalysisResponse)
    def analyze_batch_endpoint(request: BatchAnalysisRequest) -> BatchAnalysisResponse:
        return BatchAnalysisResponse(results=engine.analyze_batch(request.items))

    return application

