# TODO

> **Latent**: Multi-Dimensional Sentiment & Stance Engine (`feature/sentiment-stance-engine`).
> Authoritative schemas, dimensions, and evaluation contracts live in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md).

## Task rules

- Write one task per checkbox with a clear outcome and acceptance criteria.
- Record scope and dependencies only when they affect implementation.
- Keep legacy CS5246 tasks archived below for historical context only; do not resume legacy dashboard items unless explicitly requested.

## Task classification

- `P0..P4` describe importance and impact, not implementation cost.
- `Agent-friendly`: clear rules and acceptance; can be delegated with little confirmation.
- `Author-driven`: depends on the owner's judgment, taste, naming, direction, or model/dataset design.

---

## Active Roadmap — Sentiment & Stance Engine

### Agent-friendly

- [ ] P0 — Phase 1: Engine schema contracts & package scaffold (`latent/`)
  - **Scope:** Define typed request/response models matching `schema_version: "1.0"` (`stance`, `valence`, `arousal_rage`, `substance`, `sarcasm`, `calibration`) and `EngineBackend` protocol; add `tests/` with schema validation, clamping, and serialization unit tests.
  - **Acceptance:** `pytest` passes schema & contract tests offline; `AGENTS.md` Commands updated with the test command.

- [ ] P1 — Phase 4: CLI (`latent analyze` / `analyze-batch`) & local FastAPI service (`POST /v1/analyze`, `/v1/analyze/batch`)
  - **Scope:** Expose both real-time single-item and batch inference over the unified `EngineBackend` interface for the User-Side Wellbeing-Aware Re-ranker and Topic-Based Sentiment Polling Engine.
  - **Acceptance:** End-to-end smoke tests pass with a deterministic/mock backend and conform 100% to `docs/specs/sentiment-stance-engine-spec.md`.

### Author-driven

- [ ] P0 — Phase 2: Traditional Chinese (`zh-Hant`) & cross-lingual sarcasm + target-stance evaluation dataset (`eval/`)
  - **Scope:** Curate labeled evaluation slices covering `zh-Hant` social platforms (PTT, Threads, Dcard, YouTube) and English discussions, explicitly separating sarcasm inversion, target-aware stance (`support | oppose | neutral | unrelated`), rage-bait/arousal, and substance.
  - **Acceptance:** Versioned `eval/` dataset + automated scoring script reporting per-dimension macro-F1, sarcasm slice accuracy, and calibration metrics (ECE / Brier score).

- [ ] P1 — Phase 3: Reproducible local baseline models & confidence calibration
  - **Scope:** Evaluate lightweight fine-tuned encoder tier (e.g., DeBERTa / multilingual encoder) and local small-LLM distillation tier (Ollama), applying temperature scaling to calibrate output probabilities.
  - **Acceptance:** Baseline evaluation report checked into the repo with reproducible commands, meeting target latency (`<= 50 ms` encoder tier) and schema compliance (100%).

- [ ] P2 — Archive or clean up legacy CS5246 r/Singapore folders (`data_scrape/`, `preprocessing/`, `modelling/`, `search/`, `backend/`, `frontend/`, `notebooks/`)
  - **Decision needed:** Now that `main` preserves the CS5246 snapshot and `SingaRoar` hosts the live r/Singapore dashboard, decide whether to remove legacy folders on `feature/sentiment-stance-engine` before merging to `main` or move them under an archive directory.
  - **Acceptance:** Clean repository map and updated `README.md` / `docs/README.md` once decided.

---

## Legacy Archived (CS5246 v1 Snapshot on `main`)

_Completed phases from the original r/Singapore NLP pipeline refactor (preserved on `main`; live r/Singapore dashboard maintained in `SingaRoar`):_

- [x] Phase 1: Repository Restructuring & NUS CS5246 Attribution (Hawayo, Cindy Chin, Wkkuu)
- [x] Phase 2: Modular Python Pipeline (`preprocessing/`, `modelling/`, `search/`) & Dual-Env Notebooks
- [x] Phase 3: Decoupled Flask REST API (`backend/`) + React 19 SPA (`frontend/`)
- [x] Phase 4: Curated linguistic dictionaries (`utilities/`) & synced requirements

---

*Last updated: 2026-12-04*
