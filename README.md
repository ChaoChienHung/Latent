# Latent — Multi-Dimensional Sentiment & Stance Engine

> **Core NLP library & local inference service for target-aware stance, multi-dimensional sentiment, rage-bait detection, substance scoring, and sarcasm handling.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Repositioning Notice**: Latent originally served as a self-refinement of the NUS CS5246 Text Mining r/Singapore pipeline (preserved in Git history at `cff7ab1`; the standalone r/Singapore dashboard continues in [SingaRoar](https://github.com/ChaoChienHung/SingaRoar)). Latent now pivots on `main` into a dedicated **Multi-Dimensional Sentiment & Stance Engine** built for local-first inference across downstream applications.

---

## 🎯 Why Latent?

Standard sentiment analysis reduces human expression to a single positive/negative axis. In real social feeds and public discussions, that fails immediately:

1. **Sentiment ≠ Stance**: An angry comment may strongly *support* a policy while attacking its critics, or calmly *oppose* it with evidence.
2. **Sarcasm Inverts Literal Polarity**: Traditional Chinese and cross-lingual online threads rely heavily on irony and deadpan praise.
3. **Engagement ≠ Wellbeing or Signal**: High-arousal rage-bait drives clicks without offering informational substance.

Latent outputs a unified, calibrated JSON profile separating these dimensions so downstream applications can rank, filter, or aggregate discussions cleanly.

---

## 🧩 Core Analytical Dimensions

Full schemas, API endpoints, and calibration contracts live in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md).

| Dimension | Output | Role |
| :--- | :--- | :--- |
| **Target-Aware Stance** | `stance(target)` (`support`, `oppose`, `neutral`, `unrelated`) + score & confidence | Measures position toward a given topic, entity, or aspect |
| **Affective Valence** | `valence` (`positive`, `neutral`, `negative`) + polarity score | Captures emotional tone independent of stance |
| **Arousal & Rage-Bait** | `arousal_rage` (`calm`, `heated`, `rage_bait`) + rage-bait & toxicity scores | Separates constructive debate from inflammatory bait |
| **Substance & Aspects** | `substance` (`informative`, `conversational`, `low_value`) + extracted `aspects[]` | Scores informational value and extracts discussion facets |
| **Sarcasm Guard** | `sarcasm` (`is_sarcastic`, confidence, `inversion_applied`) | Detects irony so surface praise does not flip polarity/stance |

### Downstream Consumers

- **User-Side Wellbeing-Aware Re-ranker**: Local feed re-ranking layer optimizing for user wellbeing, substance, and low rage-bait.
- **Topic-Based Sentiment Polling Engine**: Multi-platform topic crawler and polling analyzer producing calibrated, de-biased stance distributions and aspect summaries.

---

## 📚 Terminology

- **Engine Spec**: [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md) — authoritative definition of input/output JSON schemas, dimensions, and evaluation contracts.
- **Realtime vs. Batch Mode**: Low-latency single-item inference (for feed re-ranking) vs. throughput-oriented batch inference (for multi-platform polling corpora).
- **Calibration**: Post-hoc probability scaling (e.g., temperature scaling) verified by ECE and Brier score so confidence values are meaningful downstream.
- **Legacy Pipeline**: The original NUS CS5246 r/Singapore 10-stage pipeline (`data_scrape/`, `preprocessing/`, `modelling/`, `search/`, `backend/`, `frontend/`, `notebooks/`), preserved in Git history (`cff7ab1`) and kept untouched on disk until archived or replaced.

---

## 📂 Repository Map

Active engine development is tracked in [TODO.md](TODO.md) and specified in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md). Legacy CS5246 folders remain in the repository during the transition:

```text
Latent/
├── latent/                                   # Core Sentiment & Stance Engine package
│   ├── schemas.py                            # v1.0 Pydantic request/response & bounds contracts
│   ├── backend.py                            # EngineBackend protocol, LexiconBaseline, OllamaBackend
│   ├── engine.py                             # LatentEngine library facade
│   ├── api.py                                # Local FastAPI service (/health, /v1/analyze, /v1/analyze/batch)
│   ├── metrics.py                            # Macro-F1, ECE, Brier score, and latency evaluation
│   └── cli.py                                # `python3 -m latent` CLI (analyze, analyze-batch, eval, serve)
├── eval/                                     # Labeled zh-Hant & cross-lingual evaluation sets (seed_v1.jsonl)
├── tests/                                    # Offline unit, FastAPI TestClient, CLI, and eval tests
├── docs/
│   ├── specs/
│   │   ├── sentiment-stance-engine-spec.md   # Authoritative engine schema & eval contract
│   │   ├── pipeline-spec.md                  # Legacy CS5246 pipeline spec
│   │   └── dashboard-spec.md                 # Legacy CS5246 dashboard spec
│   ├── rules/                                # Pipeline & dashboard non-regression rules
│   ├── workflows/                            # Legacy pipeline runbooks
│   ├── tech/                                 # Tech stack notes
│   ├── agents/                               # Portable agent guardrails, provenance, Evals
│   └── README.md                             # docs/ classification and feature navigation
│
├── data_scrape/, preprocessing/, modelling/,
│   search/, backend/, frontend/, notebooks/,
│   utilities/, artifacts/, scripts/          # Legacy CS5246 r/Singapore modules (frozen)
│
├── AGENTS.md                                 # Root agent instructions and invariants
├── HANDOFF.md                                # Latest stopping point for agent handoff
├── TODO.md                                   # Active Sentiment & Stance Engine roadmap
├── REVIEW.md                                 # Completed work awaiting human review
└── README.md                                 # Project entry point (this file)
```

---

## 🏃 Everyday Workflow

### Quick start (Core Engine)

```bash
python3 -m unittest discover -s tests -v
python3 -m latent eval --dataset eval/seed_v1.jsonl
python3 -m latent analyze --text "這更新真是太棒了，修好一個 bug 多出三個新 bug 呢" --target "新版系統更新" --json
python3 -m latent serve --port 8100
```

1. Review [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md) and pick the next task from [TODO.md](TODO.md).
2. Keep input/output schemas, calibration contracts, and unit tests aligned with the spec.
3. Update `HANDOFF.md` and affected docs when milestones are reached.

---

## 🗂️ Documentation Ownership

This is the only full map of which file owns what; other files link here in one line instead of copying it. `docs/` internal classification lives in [docs/README.md](docs/README.md).

- **Project and documentation entry points**
  - `README.md`: Shared entry point (vision, dimensions, terminology, repository map, workflow, this map).
  - [docs/README.md](docs/README.md): `docs/` classification, placement rules, and feature-to-doc navigation.
- **Agent guidance and detailed docs**
  - [AGENTS.md](AGENTS.md): Agent essentials, repo-wide invariants, git conventions, and entry points.
  - [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md): Authoritative schema, dimensions, deployment tiers, and evaluation contract.
  - Legacy subsystem docs: [docs/rules/pipeline-rules.md](docs/rules/pipeline-rules.md), [docs/rules/dashboard-rules.md](docs/rules/dashboard-rules.md), [docs/specs/pipeline-spec.md](docs/specs/pipeline-spec.md), [docs/specs/dashboard-spec.md](docs/specs/dashboard-spec.md), [docs/workflows/pipeline-workflow.md](docs/workflows/pipeline-workflow.md), [docs/tech/tech-stack.md](docs/tech/tech-stack.md).
  - [docs/agents/](docs/agents/): Portable agent pack (guardrails, provenance, Evals, workflows).
- **Work tracking**
  - [HANDOFF.md](HANDOFF.md): Latest stopping point.
  - [TODO.md](TODO.md): Active Sentiment & Stance Engine backlog (plus archived legacy phases).
  - [REVIEW.md](REVIEW.md): Completed work awaiting human review.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
