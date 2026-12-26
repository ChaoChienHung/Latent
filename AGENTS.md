# AGENTS

Root instructions and **repo-wide non-regression invariants** for Latent. Latent is a **Multi-Dimensional Sentiment & Stance Engine**: a local-first Python NLP library, CLI, and API service outputting calibrated `stance(target)`, `valence`, `arousal_rage`, `substance`, and `sarcasm` predictions. Shared terminology, repository map, everyday workflow, and the only full documentation-ownership map live in [README.md](README.md); `docs/` classification and feature-to-doc routes live in [docs/README.md](docs/README.md).

## Related

- `README.md`: terminology, repository map, everyday workflow, and the full documentation-ownership map.
- `docs/`: contracts, procedures, guides, and implementation notes; enter through `docs/README.md`.
- `skills/`: portable task procedures (none yet); check triggers as described in Documentation & Skills below.

## Commands

Run the engine unit tests, baseline evaluation, or relevant syntax checks before finishing:

```bash
make test                                 # Schema, API, CLI, pipeline, and scoring tests
make eval RUN=<name>                      # Reproducible F1, ECE, Brier, and latency report
```

## Boundaries

### Always

- **Enter through the indexes first (unconditional)**: before any non-trivial task, do both steps in Documentation & Skills (`docs/README.md` routes, `skills/` triggers) and read `README.md` (Terminology, Repository Map, Documentation ownership). When resuming work, read `HANDOFF.md` and check `git status --short`.
- Read [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md) before designing or implementing core engine modules, schemas, or evaluation scripts.
- **Preserve existing comments and docstrings** — do not remove documentation that is unrelated to your changes.
- **Follow existing code style** — match the conventions already used in the file you're editing.
- Keep documentation coherent as a whole: when editing any doc, read surrounding sections to prevent contradictions, duplication, or awkward local patches.
- Review your diff and run the commands above before finishing; report what was verified and what was not.
- **Working with the user**: act as an equal collaborator; when you disagree or see a risk, say so and give your reasons. Label guesses as guesses, and ask when the purpose is unclear. When explaining why, go step by step from the facts to the conclusion without skipping steps.
- Update `HANDOFF.md` when in-progress state changes or when no work remains (target <= 2,000 tokens, hard limit 6 KiB UTF-8); never copy the backlog from `TODO.md`.

### Ask first

- Changing labels in `experiments/data/` — these are hand-reviewed evaluation data.
- Installing new dependencies, deleting data, pushing, or deploying (unless already authorized by the task).
- When a contract is ambiguous or a fix would cross subsystem boundaries into a large refactor: report verified facts and the smallest workable option, then ask for the missing decision.

### Never

- Commit secrets, API keys, tokens, or credentials (e.g. `.env`).
- **Commit local data or model files** — `*.csv`, `*.npz`, `*.npy`, `*.joblib`, and `__pycache__/` are gitignored. Only code, configs, docs, and `experiments/data/` go in version control.
- Treat unassigned items in `TODO.md` or `REVIEW.md` as active work to resume.

## Documentation & Skills

This file holds no task-to-document routes: they live in one place so they can grow without growing this file. No agent loads these folders automatically, so before any non-trivial task:

1. **`docs/`**: read `docs/README.md` and open every document it routes the task to. To add a route, edit `docs/README.md`, not this file.
2. **`skills/`**: this repo has none yet. Once added, list triggers with `grep -H '^description:' skills/*/SKILL.md`; when a description's `Use when ...` matches, read that `SKILL.md` in full and follow it.

Repo-specific procedures go in `docs/workflows/`; portable, self-contained ones go in `skills/` (placement rules in `docs/README.md`).

## Repo-wide non-regression invariants

- **Engine schema & calibration contract**: All new engine inference paths (library, CLI, local HTTP API) must strictly conform to the `schema_version: "1.0"` JSON contract and separate `stance`, `valence`, `arousal_rage`, `substance`, and `sarcasm` dimensions defined in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md).
- **Local-first & zero hidden cloud dependency**: Core inference must support local execution (lightweight fine-tuned encoder or distilled local LLM) without requiring paid remote APIs.

## Git conventions

- **Commit messages**: Use conventional commits format: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`
- **Branch naming**: `feature/<name>`, `fix/<name>`, `docs/<name>`

## Experiments and app

Layout and commands: [experiments/README.md](experiments/README.md) and [app/README.md](app/README.md).

- `app/` never imports from `experiments/`. Experiments use `app/core/`, and the `app` baseline uses only the app's own nodes, so what is measured is what ships.
- `app/<Feature>/` holds exactly one `pipeline.json`. Candidates stay in `experiments/Pipeline/<Feature>/<candidate>/`.
- Everything about a variant stays in its folder. Variants never import from each other, and a variant with a logged result is frozen: copy it to change it.
- Change one node per comparison, and record the expectation before running.
- A method enters `app/` only with a clear gain on a test set that was not used for tuning. The owner decides; copy it, and leave the variant in place.
- Weights, private data, and caches never go into git. Ask before downloading models or datasets; state the source and size.

## Engineering discipline & tracking

- **Turn repeated mistakes into executable constraints**: reproduce recurring bugs or review findings and add a targeted automated check in `app/tests/` or beside the code in `experiments/`. Reserve prose rules for judgments that cannot be checked reliably.
- **Documentation ownership**: [README.md](README.md) (Documentation ownership) is the only full map of which file owns what; elsewhere, link to it in one line. Update `docs/README.md` when routing changes and the `README.md` Repository Map only when a folder's responsibility changes.

*This file is meant to evolve. Add rules as new patterns emerge.*
