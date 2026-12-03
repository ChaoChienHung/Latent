# Agent Guardrails

This document complements [AGENTS.md](../../AGENTS.md) with tool-agnostic boundaries across any AI coding agent (Antigravity, Claude Code, Codex, Cursor, etc.).

## Soft Rules vs. Hard Guardrails

Keep judgment-based preferences in Markdown prose; enforce non-negotiable invariants with deterministic scripts, schemas, hooks, or automated tests.

| Layer | Purpose | Where it lives in Latent |
| --- | --- | --- |
| **Soft Rules (Prose)** | Code style, notebook and dashboard conventions, doc ownership, review habits | `AGENTS.md`, `docs/rules/pipeline-rules.md`, `docs/rules/dashboard-rules.md`, `README.md` (Documentation ownership) |
| **Hard Guardrails (Deterministic)** | Catch syntax errors, lint and build regressions, notebook outputs/setup drift, committed data files | `python -m py_compile`, `make lint`, `make build`, `scripts/convert_notebooks.py`, `.gitignore` |

## Non-Negotiable Boundaries

Repo-wide invariants live in [AGENTS.md](../../AGENTS.md#repo-wide-non-regression-invariants); only agent-collaboration boundaries are added here.

- **Generated data & models**: `backend/data/`, `backend/models/`, and `intermediate_data/` are produced by [../workflows/pipeline-workflow.md](../workflows/pipeline-workflow.md); never hand-edit or commit them.
- **Hand-curated dictionaries**: `utilities/singlish_dictionary.json` and `utilities/slang_dictionary.csv` change only with the owner's explicit approval.
- **Secrets**: Reddit/PRAW credentials stay out of the repo (`.env` is never committed); agents never print, copy, or commit them.
- **Local environments**: `frontend/node_modules/` and Python virtual environments are local and gitignored; installing new dependencies needs the user's OK.
