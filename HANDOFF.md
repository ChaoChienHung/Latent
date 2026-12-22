# Handoff

## Snapshot

- Updated: 2026-12-22. Branch: `main`.
- Stopping point: the repository is split into `app/` (CLI, API, engine, the word-list pipeline) and `experiments/` (scoring, `seed_v1`, the Ollama variant). `python3 -m latent` became `python3 app/cli.py`, and `eval` became `make eval`. The `--backend ollama` option is gone: Ollama is now a candidate in `experiments/`.
- Verification: all 20 seed analyses and every F1, ECE, and Brier value match the version before the split. `make test` passes. The Ollama variant has not been run against a server.

## In-progress work

### Multi-Dimensional Sentiment & Stance Engine

- **Background**: Shared local-first NLP core powering both the User-Side Wellbeing-Aware Re-ranker and the Topic-Based Sentiment Polling Engine.
- **Status**: Phase 1 (schema contracts), CLI, FastAPI service, starter 20-example `seed_v1` set, and heuristic baseline are implemented and verified offline.
- **Next steps**:
  1. Phase 2 (`TODO.md`): Expand `experiments/data/` with larger human-labeled multi-platform `zh-Hant` + `en` datasets.
  2. Phase 3 (`TODO.md`): Benchmark fine-tuned neural encoders / distilled local Ollama models with temperature-scaled probability calibration.
