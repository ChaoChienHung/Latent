# Agent Evals

Explicit acceptance criteria and verification gates for agent-driven edits in Latent.

## Baseline Engineering Gates

Run the commands in [AGENTS.md](../../AGENTS.md#commands): unit tests, the baseline evaluation report, and a syntax check.

## Workflow Eval Criteria

1. **Correctness / Schema**: Library, CLI, and API output conforms to the `schema_version: "1.0"` contract in the [engine spec](../specs/sentiment-stance-engine-spec.md).
2. **Boundary safety**: Labeled data in `experiments/data/` changes only when the task says so; no local data or model files enter git.
3. **Reviewability**: Report metric changes against the previous baseline, including regressions, and state the dataset size.
