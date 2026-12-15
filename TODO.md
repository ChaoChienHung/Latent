# TODO

> **Latent**: Multi-Dimensional Sentiment & Stance Engine.
> Authoritative schemas, dimensions, and evaluation contracts live in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md).

## Task rules

- Write one task per checkbox with a clear outcome and acceptance criteria.
- Record scope and dependencies only when they affect implementation.
- Keep legacy CS5246 tasks archived below for historical context only; do not resume legacy dashboard items unless explicitly requested.
- A task may be a broad direction with optional sub-items nested two spaces under it (`  - [ ]`). Put acceptance on the parent when the sub-items are steps toward it, or on each sub-item when they ship separately.
- Check a parent only after every sub-item is checked or removed; `python3 tools/check_docs.py` flags a checked item with an unchecked sub-item.

## Task classification

- `P0..P4` describe importance and impact, not implementation cost.
- `Agent-friendly`: clear rules and acceptance; can be delegated with little confirmation.
- `Author-driven`: depends on the owner's judgment, taste, naming, direction, or model/dataset design.

---

## Active Roadmap — Sentiment & Stance Engine

### Agent-friendly

- [x] P0 — Phase 1: Engine schema contracts & package scaffold (`latent/`)
  - **Scope:** Implemented Pydantic v2 `schema_version: "1.0"` contracts (`latent/schemas.py`), `EngineBackend` protocol + deterministic bilingual `LexiconBaselineBackend` + optional `OllamaBackend` (`latent/backend.py`), `LatentEngine` facade (`latent/engine.py`), and offline tests (`tests/test_engine.py`).
  - **Verification:** `python3 -m unittest discover -s tests -v` (9/9 passing).

- [x] P1 — Phase 4: CLI (`python3 -m latent analyze` / `analyze-batch` / `eval` / `serve`) & local FastAPI service (`POST /v1/analyze`, `/v1/analyze/batch`)
  - **Scope:** Implemented `latent/cli.py` and `latent/api.py`, exposing single-item and batch inference over `EngineBackend`.
  - **Verification:** FastAPI `TestClient` and CLI subprocess smoke checks passing in `tests/test_engine.py`.

### Author-driven

- [ ] P0 — Phase 2: Expand Traditional Chinese (`zh-Hant`) & cross-lingual sarcasm + target-stance evaluation dataset (`eval/`)
  - **Scope:** Starter 20-item `eval/seed_v1.jsonl` and automated scoring script (`latent/metrics.py`) are live; expand to a larger human-verified multi-platform benchmark (PTT, Threads, Dcard, YouTube) with harder implicit sarcasm and target-stance pairs.
  - **Acceptance:** Expanded `eval/` dataset + automated scoring script reporting per-dimension macro-F1, sarcasm slice accuracy, and calibration metrics (ECE / Brier score).

- [ ] P1 — Phase 3: Train/evaluate neural encoder & local small-LLM distillation backends with probability calibration
  - **Scope:** Heuristic `LexiconBaselineBackend` (`latent-baseline-lexicon-v1`) is live as the baseline floor (`eval/seed_v1.jsonl`: stance F1 0.9222, valence F1 0.9221, arousal F1 1.0000, substance F1 0.8519, sarcasm slice recall 1.0000, schema 100%). Next, evaluate fine-tuned encoders (DeBERTa / multilingual encoder) and local small-LLM distillation (Ollama) with temperature scaling.
  - **Acceptance:** Neural/distilled baseline evaluation report checked into the repo beating or matching the heuristic baseline on an expanded `eval/` set with calibrated probabilities (low ECE) and `<= 50 ms` encoder-tier latency.

- [ ] P2 — Archive or clean up legacy CS5246 r/Singapore folders (`data_scrape/`, `preprocessing/`, `modelling/`, `search/`, `backend/`, `frontend/`, `notebooks/`)
  - **Decision needed:** Now that Git history (`cff7ab1`) preserves the CS5246 snapshot and `SingaRoar` hosts the live r/Singapore dashboard, decide whether to remove legacy folders on `main` or move them under an archive directory.
  - **Acceptance:** Clean repository map and updated `README.md` / `docs/README.md` once decided.

---

## Legacy Archived (CS5246 v1 Snapshot in Git History `cff7ab1`)

_Completed phases from the original r/Singapore NLP pipeline refactor (preserved in Git history; live r/Singapore dashboard maintained in `SingaRoar`):_

- [x] Phase 1: Repository Restructuring & NUS CS5246 Attribution (Hawayo, Cindy Chin, Wkkuu)
- [x] Phase 2: Modular Python Pipeline (`preprocessing/`, `modelling/`, `search/`) & Dual-Env Notebooks
- [x] Phase 3: Decoupled Flask REST API (`backend/`) + React 19 SPA (`frontend/`)
- [x] Phase 4: Curated linguistic dictionaries (`utilities/`) & synced requirements

---

*Last updated: 2026-12-04*
