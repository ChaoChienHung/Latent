# Agent Workflows

Tool-agnostic workflow lifecycle (`Scope → Build → Eval → Schedule`) for designing, grading, and scheduling recurring agent tasks in Latent.

## Scope → Build → Eval → Schedule

1. **Scope**: Define a minimal v0 boundary—target inputs, allowed write paths, read-only sources, and explicit non-goals.
2. **Build**: Reuse existing shared modules, schemas, and single-source pipelines rather than ad-hoc scripts.
3. **Eval**: Verify manually against [evals.md](evals.md) criteria before automating.
4. **Schedule**: Only after manual runs pass Eval consistently, attach a schedule or batch cadence and route summaries to a reviewable output folder.

## Candidate Workflows

- **Baseline evaluation run**: run `make eval` on an expanded set in `experiments/data/` and compare with the last recorded metrics; Eval gate: 100% schema conformance and no unexplained drop in any dimension.
