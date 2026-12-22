# Agent Guardrails

This document complements [AGENTS.md](../../AGENTS.md) with tool-agnostic boundaries across any AI coding agent (Antigravity, Claude Code, Codex, Cursor, etc.).

## Soft Rules vs. Hard Guardrails

Keep judgment-based preferences in Markdown prose; enforce non-negotiable invariants with deterministic scripts, schemas, hooks, or automated tests.

| Layer | Purpose | Where it lives in Latent |
| --- | --- | --- |
| **Soft Rules (Prose)** | Code style, doc ownership, review habits | `AGENTS.md`, `README.md` (Documentation ownership) |
| **Hard Guardrails (Deterministic)** | Catch schema drift, regressions, broken doc links, committed data files | `app/core/schemas.py`, `app/tests/`, `tools/check_docs.py`, `.gitignore` |

## Non-Negotiable Boundaries

Repo-wide invariants live in [AGENTS.md](../../AGENTS.md#repo-wide-non-regression-invariants); only agent-collaboration boundaries are added here.

- **Labeled evaluation data**: never adjust labels in `experiments/data/` to make a metric pass.
- **Secrets**: agents never print, copy, or commit credentials (`.env` is never committed).
- **Local environments**: Python virtual environments are local and gitignored; installing new dependencies needs the user's OK.
