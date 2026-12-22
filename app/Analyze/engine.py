"""High-level facade for the Latent Multi-Dimensional Sentiment & Stance Engine."""

from __future__ import annotations

from typing import Literal

from app.core.pipeline import Runner, feature
from app.core.schemas import AnalysisRequest, AnalysisResult


class LatentEngine:
    """Main library entrypoint: runs the pipeline chosen for Analyze."""

    def __init__(self) -> None:
        self.dag, nodes, weights = feature("Analyze")
        self.runner = Runner(nodes, weights)

    @property
    def model_id(self) -> str:
        return self.runner.module(self.dag["nodes"][self.dag["output"]]["use"]).MODEL_ID

    def analyze(
        self,
        text: str,
        *,
        target: str | None = None,
        context: str | None = None,
        lang: str = "auto",
        mode: Literal["realtime", "batch"] = "realtime",
        request_id: str | None = None,
    ) -> AnalysisResult:
        """Analyze raw text across stance, valence, arousal/rage, substance, and sarcasm."""
        payload: dict[str, object] = {
            "text": text,
            "target": target,
            "context": context,
            "lang": lang,
            "mode": mode,
        }
        if request_id is not None:
            payload["id"] = request_id
        request = AnalysisRequest(**payload)
        return self.analyze_request(request)

    def analyze_request(self, request: AnalysisRequest) -> AnalysisResult:
        return AnalysisResult(**self.runner.run(self.dag, request.model_dump(mode="json"), {}))

    def analyze_batch(self, requests: list[AnalysisRequest]) -> list[AnalysisResult]:
        return [self.analyze_request(request) for request in requests]
