# Agent Evals

Explicit acceptance criteria and verification gates for agent-driven edits and automated workflows in Latent.

## Baseline Engineering Gates

Per-check commands live in [AGENTS.md](../../AGENTS.md#commands). There is no automated test suite yet (tracked in [TODO.md](../../TODO.md)); the current gate is:

- `python -m py_compile` on every changed Python module — no syntax errors.
- `make lint` — zero ESLint errors in `frontend/` (when frontend files change).
- `make build` — the frontend production bundle builds (when frontend files change).
- Notebooks committed without outputs and with the dual-environment setup cell (`scripts/convert_notebooks.py`).

## Workflow Eval Criteria

1. **Correctness / Schema**: Each pipeline stage's output keeps the columns downstream stages and `backend/app.py` expect ([../specs/dashboard-spec.md](../specs/dashboard-spec.md#datasets)); API responses keep the shapes in the dashboard spec.
2. **Boundary safety**: Hand-curated dictionaries in `utilities/` and generated data in `backend/data/`, `backend/models/`, `intermediate_data/` remain untouched unless the task says otherwise; no data files enter git.
3. **Degradation & Reviewability**: Scripts log failures through `logging` instead of silently dropping rows; outputs land in `intermediate_data/` or `artifacts/` where they can be inspected.
