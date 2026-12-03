"""Evaluation and probability calibration metrics for Latent."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from latent.backend import EngineBackend
from latent.schemas import AnalysisRequest, AnalysisResult


def _macro_f1(y_true: list[str], y_pred: list[str]) -> float:
    labels = sorted(set(y_true) | set(y_pred))
    if not labels:
        return 0.0
    f1_scores: list[float] = []
    for label in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)
        denom = (2 * tp) + fp + fn
        f1_scores.append((2 * tp / denom) if denom > 0 else 0.0)
    return round(sum(f1_scores) / len(f1_scores), 4)


def _accuracy(y_true: list[Any], y_pred: list[Any]) -> float:
    if not y_true:
        return 0.0
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    return round(correct / len(y_true), 4)


def _expected_calibration_error(confidences: list[float], correct: list[int], n_bins: int = 10) -> float:
    if not confidences:
        return 0.0
    n = len(confidences)
    ece = 0.0
    for b in range(n_bins):
        low = b / n_bins
        high = (b + 1) / n_bins
        indices = [
            i
            for i, c in enumerate(confidences)
            if (low <= c <= high if b == n_bins - 1 else low <= c < high)
        ]
        if not indices:
            continue
        bin_acc = sum(correct[i] for i in indices) / len(indices)
        bin_conf = sum(confidences[i] for i in indices) / len(indices)
        ece += (len(indices) / n) * abs(bin_acc - bin_conf)
    return round(ece, 4)


def _brier_score(confidences: list[float], correct: list[int]) -> float:
    if not confidences:
        return 0.0
    return round(sum((c - y) ** 2 for c, y in zip(confidences, correct)) / len(confidences), 4)


def _percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))
    return round(ordered[idx], 3)


def evaluate_dataset(dataset_path: str | Path, backend: EngineBackend) -> dict[str, Any]:
    """Evaluate a backend on a JSONL benchmark file and report F1, ECE, Brier, and latency."""
    rows = []
    with open(dataset_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if stripped:
                rows.append(json.loads(stripped))

    requests = [
        AnalysisRequest(
            id=row["id"],
            text=row["text"],
            lang=row.get("lang", "auto"),
            target=row.get("target"),
            context=row.get("context"),
            mode="batch",
        )
        for row in rows
    ]

    predictions = backend.analyze_batch(requests)
    schema_valid = sum(1 for pred in predictions if isinstance(pred, AnalysisResult) and pred.schema_version == "1.0")

    dimensions: dict[str, dict[str, float]] = {}
    for dim_key, pred_extract, conf_extract in (
        ("stance", lambda r: r.stance.label, lambda r: r.stance.confidence),
        ("valence", lambda r: r.valence.label, lambda r: r.valence.confidence),
        ("arousal_rage", lambda r: r.arousal_rage.label, lambda r: r.arousal_rage.confidence),
        ("substance", lambda r: r.substance.label, lambda r: r.substance.score),
    ):
        y_true = [row["gold"][dim_key] for row in rows]
        y_pred = [pred_extract(pred) for pred in predictions]
        confs = [conf_extract(pred) for pred in predictions]
        correct = [1 if t == p else 0 for t, p in zip(y_true, y_pred)]
        dimensions[dim_key] = {
            "macro_f1": _macro_f1(y_true, y_pred),
            "accuracy": _accuracy(y_true, y_pred),
            "ece": _expected_calibration_error(confs, correct),
            "brier": _brier_score(confs, correct),
        }

    sar_true = [bool(row["gold"]["is_sarcastic"]) for row in rows]
    sar_pred = [pred.sarcasm.is_sarcastic for pred in predictions]
    sar_confs = [pred.sarcasm.confidence for pred in predictions]
    sar_correct = [1 if t == p else 0 for t, p in zip(sar_true, sar_pred)]
    sarcasm_only_indices = [i for i, flag in enumerate(sar_true) if flag]

    latencies = [pred.latency_ms for pred in predictions]

    return {
        "model_id": backend.model_id,
        "dataset": str(dataset_path),
        "num_examples": len(rows),
        "schema_conformance_rate": round(schema_valid / max(1, len(rows)), 4),
        "dimensions": dimensions,
        "sarcasm": {
            "macro_f1": _macro_f1([str(x) for x in sar_true], [str(x) for x in sar_pred]),
            "accuracy": _accuracy(sar_true, sar_pred),
            "sarcastic_slice_recall": _accuracy(
                [sar_true[i] for i in sarcasm_only_indices],
                [sar_pred[i] for i in sarcasm_only_indices],
            ),
            "ece": _expected_calibration_error(sar_confs, sar_correct),
            "brier": _brier_score(sar_confs, sar_correct),
        },
        "latency_ms": {
            "p50": _percentile(latencies, 0.50),
            "p95": _percentile(latencies, 0.95),
        },
    }
