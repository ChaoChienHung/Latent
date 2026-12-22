"""How results are judged. This is the only file to replace when the metric changes.

  keep(result)           what to save of a pipeline's result for one case
  correct(case, output)  whether that case counts as solved; used for the paired test
  score(cases, outputs)  metrics to report; core.compare shows the top-level numbers
"""

from __future__ import annotations

import math
from typing import Any

DIMENSIONS = {"stance": "confidence", "valence": "confidence", "arousal_rage": "confidence", "substance": "score"}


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


def keep(result):
    return result


def correct(case, output):
    gold = case["expected"]
    return all(output[d]["label"] == gold[d] for d in DIMENSIONS) and output["sarcasm"]["is_sarcastic"] == bool(gold["is_sarcastic"])


def score(cases, outputs):
    gold, predictions = [c["expected"] for c in cases], [outputs[c["id"]] for c in cases]
    details = {}

    def judge(name, y_true, y_pred, confidences):
        hits = [int(t == p) for t, p in zip(y_true, y_pred)]
        details[name] = {"macro_f1": _macro_f1([str(y) for y in y_true], [str(y) for y in y_pred]),
                         "accuracy": _accuracy(y_true, y_pred),
                         "ece": _expected_calibration_error(confidences, hits), "brier": _brier_score(confidences, hits)}

    for d, confidence in DIMENSIONS.items():
        judge(d, [g[d] for g in gold], [p[d]["label"] for p in predictions], [p[d][confidence] for p in predictions])
    sarcastic = [bool(g["is_sarcastic"]) for g in gold]
    found = [p["sarcasm"]["is_sarcastic"] for p in predictions]
    judge("sarcasm", sarcastic, found, [p["sarcasm"]["confidence"] for p in predictions])
    details["sarcasm"]["sarcastic_slice_recall"] = _accuracy([True] * sum(sarcastic), [f for f, s in zip(found, sarcastic) if s])
    latencies = [p["latency_ms"] for p in predictions]
    details["latency_ms"] = {"p50": _percentile(latencies, 0.50), "p95": _percentile(latencies, 0.95)}
    return {**{f"{d}_f1": details[d]["macro_f1"] for d in (*DIMENSIONS, "sarcasm")}, "details": details}
