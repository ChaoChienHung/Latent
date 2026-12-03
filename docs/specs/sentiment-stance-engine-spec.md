# Multi-Dimensional Sentiment & Stance Engine Specification

This document is the authoritative specification for Latent's core **Multi-Dimensional Sentiment & Stance Engine**.

> Legacy note: The NUS CS5246 r/Singapore analytics pipeline remains preserved in Git history (`cff7ab1`) and frozen in legacy folders (`data_scrape/`, `preprocessing/`, `modelling/`, `search/`, `backend/`, `frontend/`, `notebooks/`), while [SingaRoar](https://github.com/ChaoChienHung/SingaRoar) serves as the standalone r/Singapore analytics dashboard.

---

## 1. Purpose & Downstream Consumers

Single-axis positive/negative sentiment classifiers conflate affective polarity with stance toward a specific topic, fail on social-media sarcasm, and cannot separate calm disagreement from high-arousal rage-bait. Latent provides a shared, local-first NLP core (Python library + CLI + local HTTP API) serving two primary downstream consumers:

| Consumer | Execution Mode | Primary Dimensions Used | Latency Target |
| :--- | :--- | :--- | :--- |
| **User-Side Wellbeing-Aware Re-ranker** | Real-time single-item / small-batch inference | `valence`, `arousal_rage`, `substance`, `sarcasm` | Low-latency local inference (`<= 50 ms` / post on GPU/Apple Silicon for encoder tier) |
| **Topic-Based Sentiment Polling Engine** | High-throughput offline batch inference | `stance(target)`, `valence`, `arousal_rage`, `substance`, `sarcasm` | Throughput-optimized batching across multi-platform scraped threads |

---

## 2. Core Analytical Dimensions

Every prediction cleanly separates **target-directed stance** from **affective polarity**, **emotional arousal / rage-bait**, **substantive informational value**, and **sarcasm**.

### 2.1 `stance` (Target-Aware Stance)

Measures the author's position toward an explicit `target` (topic, product, policy, entity, or aspect).

- `label`: `"support" | "oppose" | "neutral" | "unrelated"`
- `score`: continuous directional polarity in `[-1.0, 1.0]` (`-1.0` = strongly opposing, `0.0` = neutral/unrelated, `+1.0` = strongly supporting)
- `confidence`: calibrated probability in `[0.0, 1.0]`
- When `target` is omitted or empty, `stance` defaults to `{"target": null, "label": "unrelated", "score": 0.0, "confidence": 0.0}`.

### 2.2 `valence` (Affective Polarity)

Measures overall emotional valence independent of target agreement (e.g., an angry critique of an opponent vs. a calm endorsement).

- `label`: `"positive" | "neutral" | "negative"`
- `score`: continuous polarity in `[-1.0, 1.0]`
- `confidence`: calibrated probability in `[0.0, 1.0]`

### 2.3 `arousal_rage` (Arousal, Toxicity & Rage-Bait)

Measures emotional activation, inflammatory framing, and hostility so downstream systems can distinguish constructive criticism from engagement-baiting outrage.

- `label`: `"calm" | "heated" | "rage_bait"`
- `rage_bait_score`: probability/intensity in `[0.0, 1.0]`
- `toxicity_score`: probability/intensity in `[0.0, 1.0]`
- `confidence`: calibrated probability in `[0.0, 1.0]`

### 2.4 `substance` (Informational & Constructive Value)

Measures whether a post carries concrete reasoning, lived experience, evidence, or helpful context versus low-value noise or knee-jerk reaction.

- `label`: `"informative" | "conversational" | "low_value"`
- `score`: continuous value in `[0.0, 1.0]`
- `aspects`: list of short canonical aspect/topic tags extracted from the text (e.g., `["pricing", "latency"]`)

### 2.5 `sarcasm` (Irony & Anti-Inversion Guard)

Social media—especially Traditional Chinese / Taiwanese communities (PTT, Threads, Dcard, YouTube comments)—heavily uses sarcasm, deadpan praise, and rhetorical inversion.

- `is_sarcastic`: `boolean`
- `confidence`: calibrated probability in `[0.0, 1.0]`
- `inversion_applied`: `boolean` — signals whether downstream `valence` and `stance` scores already account for detected irony rather than reading literal surface tokens.

---

## 3. Input & Output JSON Schema (`v1`)

### 3.1 Single-Item Request (`POST /v1/analyze` / Python `analyze()`)

```json
{
  "id": "post_001",
  "text": "這更新真是太棒了，修好一個 bug 多出三個新 bug 呢",
  "lang": "zh-Hant",
  "target": "新版系統更新",
  "context": "留言回應官方更新公告",
  "mode": "realtime"
}
```

| Field | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `string` | No | Caller-supplied correlation ID (generated if omitted) |
| `text` | `string` | Yes | Non-empty raw post/comment text |
| `lang` | `string` | No | BCP-47 hint (`"zh-Hant"`, `"en"`, `"auto"`; defaults to `"auto"`) |
| `target` | `string \| null` | No | Target entity/topic for `stance(target)` evaluation |
| `context` | `string \| null` | No | Optional parent post or thread context for disambiguating replies/sarcasm |
| `mode` | `string` | No | `"realtime"` (default) or `"batch"` |

### 3.2 Batch Request (`POST /v1/analyze/batch`)

```json
{
  "items": [
    { "id": "post_001", "text": "...", "target": "..." },
    { "id": "post_002", "text": "...", "target": "..." }
  ]
}
```

### 3.3 Single-Item Response (`schema_version: "1.0"`)

```json
{
  "schema_version": "1.0",
  "id": "post_001",
  "lang_detected": "zh-Hant",
  "stance": {
    "target": "新版系統更新",
    "label": "oppose",
    "score": -0.82,
    "confidence": 0.87
  },
  "valence": {
    "label": "negative",
    "score": -0.68,
    "confidence": 0.84
  },
  "arousal_rage": {
    "label": "heated",
    "rage_bait_score": 0.34,
    "toxicity_score": 0.12,
    "confidence": 0.81
  },
  "substance": {
    "label": "conversational",
    "score": 0.42,
    "aspects": ["stability", "regression"]
  },
  "sarcasm": {
    "is_sarcastic": true,
    "confidence": 0.91,
    "inversion_applied": true
  },
  "calibration": {
    "calibrated": true,
    "method": "temperature_scaling"
  },
  "model_id": "latent-encoder-v1",
  "latency_ms": 18.4
}
```

### 3.4 CLI Interface

```bash
latent analyze --text "..." --target "..." --lang zh-Hant --json
latent analyze-batch --input items.jsonl --output results.jsonl --target "..."
```

---

## 4. Model & Local-First Deployment Strategy

Latent targets **zero-cloud-dependency local execution** with two interchangeable inference backends behind a unified `EngineBackend` interface:

1. **Lightweight Encoder Tier (Default for Realtime & High-Throughput Batch)**:
   - Fine-tuned multilingual / Chinese-English transformer encoders (e.g., DeBERTa-v3 / RoBERTa / XLM-R variants) with multi-task heads or compact adapters for target-aware stance, valence, arousal/toxicity, substance, and sarcasm.
   - Supports ONNX / quantization for fast CPU or Apple Silicon MPS execution.
2. **Local Small-LLM Teacher / Distillation Tier (Ollama / Quantized Local LLM)**:
   - Structured JSON generation with explicit reasoning prompts used both as a high-recall teacher to bootstrap/distill labeled data and as an optional high-context fallback backend.
   - Strict schema validation and deterministic clamping guarantee outputs always conform to Section 3.3.

---

## 5. Evaluation & Calibration Contract

No model update is accepted without passing the reproducible evaluation suite:

- **Evaluation Dataset (`eval/`)**:
  - Curated **Traditional Chinese (`zh-Hant`) + cross-lingual (`en`)** benchmark covering news comments, social threads, and product/policy discussions.
  - Dedicated diagnostic slices for **sarcasm / irony**, **implicit target stance**, and **high-arousal rage-bait vs. calm critique**.
- **Required Metrics**:
  - **Classification quality**: Macro-F1 and per-class F1 for `stance.label`, `valence.label`, `arousal_rage.label`, `substance.label`, and `sarcasm.is_sarcastic`.
  - **Confidence calibration**: Expected Calibration Error (ECE) and Brier score per discrete head, ensuring `confidence` is trustworthy for downstream re-ranking weights and polling confidence intervals.
  - **Invariance & latency**: Schema-conformance check (100% valid JSON) and p50/p95 inference latency benchmarks.
