# Agent Workflows

Tool-agnostic workflow lifecycle (`Scope → Build → Eval → Schedule`) for designing, grading, and scheduling recurring agent tasks in Latent.

## Scope → Build → Eval → Schedule

1. **Scope**: Define a minimal v0 boundary—target inputs, allowed write paths, read-only sources, and explicit non-goals.
2. **Build**: Reuse existing shared modules, schemas, and single-source pipelines rather than ad-hoc scripts.
3. **Eval**: Verify manually against [evals.md](evals.md) criteria before automating.
4. **Schedule**: Only after manual runs pass Eval consistently, attach a schedule or batch cadence and route summaries to a reviewable output folder.

## Candidate Workflows & Next Directions

- **Incremental scraping**: `data_scrape/scrape_incremental.py` (PRAW, cron-friendly) appends new r/Singapore posts; Eval gate: no duplicate post IDs and the cleaned schema matches Stage 1 output before rerunning later stages.
- **Unified pipeline run**: a single runner over Stages 1–9 (planned `python -m pipeline.run_all`, see [TODO.md](../../TODO.md)) writing to `intermediate_data/`; Eval gate: each stage's output columns match [../specs/pipeline-spec.md](../specs/pipeline-spec.md) and the dashboard loads.
- **Next Directions**: Small golden fixtures for `utilities/pp_class.py` and `preprocessing/` (unit tests) before any unattended run.
