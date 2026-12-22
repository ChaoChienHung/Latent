"""Ask a local Ollama model for all five dimensions.

If the server is unreachable or the answer is malformed, this fails instead of falling back
to the lexicon baseline: a silent fallback would report the baseline's score as the model's.
"""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any

from app.core.language import detect_language
from app.core.schemas import (
    AnalysisRequest,
    AnalysisResult,
    ArousalRagePrediction,
    CalibrationMeta,
    SarcasmPrediction,
    StancePrediction,
    SubstancePrediction,
    ValencePrediction,
    clamp,
)


def build_prompt(req: AnalysisRequest) -> str:
    payload = {
        "text": req.text,
        "target": req.target,
        "context": req.context,
        "lang": req.lang,
    }
    return (
        "You are a precise multi-dimensional sentiment and stance analyzer. "
        "Return ONLY a JSON object with keys: stance, valence, arousal_rage, substance, sarcasm.\n"
        "Rules:\n"
        "- stance: {label: support|oppose|neutral|unrelated, score: [-1,1], confidence: [0,1]}\n"
        "- valence: {label: positive|neutral|negative, score: [-1,1], confidence: [0,1]}\n"
        "- arousal_rage: {label: calm|heated|rage_bait, rage_bait_score: [0,1], toxicity_score: [0,1], confidence: [0,1]}\n"
        "- substance: {label: informative|conversational|low_value, score: [0,1], aspects: list[str]}\n"
        "- sarcasm: {is_sarcastic: bool, confidence: [0,1], inversion_applied: bool}\n"
        f"Input:\n{json.dumps(payload, ensure_ascii=False)}"
    )


def analyze(request: AnalysisRequest, model: str, url: str, timeout: float) -> AnalysisResult:
    started = time.perf_counter()
    body = json.dumps(
        {
            "model": model,
            "prompt": build_prompt(request),
            "format": "json",
            "stream": False,
            "options": {"temperature": 0.0},
        }
    ).encode("utf-8")
    http_req = urllib.request.Request(
        f"{url}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(http_req, timeout=timeout) as resp:
        raw_resp = json.loads(resp.read().decode("utf-8"))
    parsed: dict[str, Any] = json.loads(raw_resp.get("response", "{}"))
    stance_raw = parsed["stance"]
    val_raw = parsed["valence"]
    arousal_raw = parsed["arousal_rage"]
    sub_raw = parsed["substance"]
    sar_raw = parsed["sarcasm"]
    latency_ms = round((time.perf_counter() - started) * 1000.0, 3)

    return AnalysisResult(
        schema_version="1.0",
        id=request.id,
        lang_detected=detect_language(request.text, request.lang),
        stance=StancePrediction(
            target=request.target,
            label=stance_raw["label"],
            score=clamp(stance_raw["score"], -1.0, 1.0),
            confidence=clamp(stance_raw["confidence"], 0.0, 1.0),
        ),
        valence=ValencePrediction(
            label=val_raw["label"],
            score=clamp(val_raw["score"], -1.0, 1.0),
            confidence=clamp(val_raw["confidence"], 0.0, 1.0),
        ),
        arousal_rage=ArousalRagePrediction(
            label=arousal_raw["label"],
            rage_bait_score=clamp(arousal_raw["rage_bait_score"], 0.0, 1.0),
            toxicity_score=clamp(arousal_raw["toxicity_score"], 0.0, 1.0),
            confidence=clamp(arousal_raw["confidence"], 0.0, 1.0),
        ),
        substance=SubstancePrediction(
            label=sub_raw["label"],
            score=clamp(sub_raw["score"], 0.0, 1.0),
            aspects=[str(a) for a in sub_raw.get("aspects", [])],
        ),
        sarcasm=SarcasmPrediction(
            is_sarcastic=bool(sar_raw["is_sarcastic"]),
            confidence=clamp(sar_raw["confidence"], 0.0, 1.0),
            inversion_applied=bool(sar_raw.get("inversion_applied", sar_raw["is_sarcastic"])),
        ),
        calibration=CalibrationMeta(calibrated=False, method="ollama_zero_temp"),
        model_id=f"latent-ollama-{model}",
        latency_ms=latency_ms,
    )


def run(request, inputs, params, context):
    result = analyze(AnalysisRequest(**request), params["model"], params.get("url", "http://localhost:11434"),
                     params.get("timeout", 30.0))
    return result.model_dump(mode="json")
