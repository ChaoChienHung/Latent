"""High-level facade for the Latent Multi-Dimensional Sentiment & Stance Engine."""

from __future__ import annotations

from typing import Literal

from latent.backend import EngineBackend, LexiconBaselineBackend, create_backend
from latent.schemas import AnalysisRequest, AnalysisResult


class LatentEngine:
    """Main library entrypoint wrapping a pluggable EngineBackend."""

    def __init__(self, backend: EngineBackend | None = None) -> None:
        self.backend: EngineBackend = backend or LexiconBaselineBackend()

    @classmethod
    def from_name(cls, backend_name: str = "baseline", **kwargs: object) -> LatentEngine:
        return cls(backend=create_backend(backend_name, **kwargs))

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
        return self.backend.analyze(request)

    def analyze_request(self, request: AnalysisRequest) -> AnalysisResult:
        return self.backend.analyze(request)

    def analyze_batch(self, requests: list[AnalysisRequest]) -> list[AnalysisResult]:
        return self.backend.analyze_batch(requests)
