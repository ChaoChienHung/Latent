# AGENTS

Root instructions and **repo-wide non-regression invariants** for Latent. Latent is pivoting from the legacy NUS CS5246 r/Singapore analytics pipeline (preserved in Git history at `cff7ab1`) into the **Multi-Dimensional Sentiment & Stance Engine**: a local-first Python NLP library, CLI, and API service outputting calibrated `stance(target)`, `valence`, `arousal_rage`, `substance`, and `sarcasm` predictions. Shared terminology, repository map, everyday workflow, and the only full documentation-ownership map live in [README.md](README.md); `docs/` classification and feature-to-doc routes live in [docs/README.md](docs/README.md).

## Related

- `README.md`: terminology, repository map, everyday workflow, and the full documentation-ownership map.
- `docs/`: contracts, procedures, guides, and implementation notes; enter through `docs/README.md`.
- `skills/`: portable task procedures (none yet); check triggers as described in Documentation & Skills below.

## Commands

Run the engine unit tests, baseline evaluation, or relevant syntax checks before finishing:

```bash
python3 -m unittest discover -s tests -v              # Core schema, baseline, API, CLI, and eval tests
python3 -m latent eval --dataset eval/seed_v1.jsonl    # Reproducible F1, ECE, Brier, and latency report
python3 -m py_compile latent/*.py                      # Syntax-check engine modules
python3 scripts/convert_notebooks.py                   # Sanitize and validate legacy notebooks
make lint                                              # Legacy frontend ESLint
```

## Boundaries

### Always

- **Enter through the indexes first (unconditional)**: before any non-trivial task, do both steps in Documentation & Skills (`docs/README.md` routes, `skills/` triggers) and read `README.md` (Terminology, Repository Map, Documentation ownership). When resuming work, read `HANDOFF.md` and check `git status --short`.
- Read [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md) before designing or implementing core engine modules, schemas, or evaluation scripts.
- Read the matching subsystem rules before editing legacy CS5246 modules: [docs/rules/pipeline-rules.md](docs/rules/pipeline-rules.md) for Python modules and notebooks, [docs/rules/dashboard-rules.md](docs/rules/dashboard-rules.md) for `backend/` and `frontend/`.
- **Preserve existing comments and docstrings** — do not remove documentation that is unrelated to your changes.
- **Follow existing code style** — match the conventions already used in the file you're editing.
- Keep documentation coherent as a whole: when editing any doc, read surrounding sections to prevent contradictions, duplication, or awkward local patches.
- Review your diff and run the commands above before finishing; report what was verified and what was not.
- Update `HANDOFF.md` when in-progress state changes or when no work remains (target <= 2,000 tokens, hard limit 6 KiB UTF-8); never copy the backlog from `TODO.md`.

### Ask first

- Modifying `utilities/singlish_dictionary.json` or `utilities/slang_dictionary.csv` — these are hand-curated linguistic resources.
- Installing new dependencies, deleting data, pushing, or deploying (unless already authorized by the task).
- When a contract is ambiguous or a fix would cross subsystem boundaries into a large refactor: report verified facts and the smallest workable option, then ask for the missing decision.

### Never

- Commit secrets, API keys, tokens, or credentials (e.g. Reddit/PRAW credentials, `.env`).
- **Commit intermediate data files** — `*.csv` (except dictionaries), `*.npz`, `*.npy`, `*.joblib`, `node_modules/`, `__pycache__/` are gitignored. Only code, configs, and dictionaries go in version control.
- Hand-edit generated data in `backend/data/`, `backend/models/`, or `intermediate_data/`; regenerate it through [docs/workflows/pipeline-workflow.md](docs/workflows/pipeline-workflow.md).
- Commit notebooks with cell outputs.
- Treat unassigned items in `TODO.md` or `REVIEW.md` as active work to resume.

## Documentation & Skills

This file holds no task-to-document routes: they live in one place so they can grow without growing this file. No agent loads these folders automatically, so before any non-trivial task:

1. **`docs/`**: read `docs/README.md` and open every document it routes the task to. To add a route, edit `docs/README.md`, not this file.
2. **`skills/`**: this repo has none yet. Once added, list triggers with `grep -H '^description:' skills/*/SKILL.md`; when a description's `Use when ...` matches, read that `SKILL.md` in full and follow it.

Repo-specific procedures go in `docs/workflows/`; portable, self-contained ones go in `skills/` (placement rules in `docs/README.md`).

## Repo-wide non-regression invariants

- **Engine schema & calibration contract**: All new engine inference paths (library, CLI, local HTTP API) must strictly conform to the `schema_version: "1.0"` JSON contract and separate `stance`, `valence`, `arousal_rage`, `substance`, and `sarcasm` dimensions defined in [docs/specs/sentiment-stance-engine-spec.md](docs/specs/sentiment-stance-engine-spec.md).
- **Local-first & zero hidden cloud dependency**: Core inference must support local execution (lightweight fine-tuned encoder or distilled local LLM) without requiring paid remote APIs.
- **Legacy CS5246 snapshot intact**: Legacy r/Singapore modules (`data_scrape/`, `preprocessing/`, `modelling/`, `search/`, `backend/`, `frontend/`, `notebooks/`) remain frozen and undisturbed until explicitly archived or migrated.
- **Pre-computed backend**: `backend/app.py` is the single backend entry point; all CSV/model loading and computation happen at startup, endpoints return pre-computed data. Update `CLUSTER_LABELS` when re-clustering produces different groupings.
- **Single frontend data layer**: all data flows through `DataProvider` (`frontend/src/data/api.jsx`) and the `useData()` hook; `/api/*` is proxied to Flask on port 5000.
- **Dual-environment notebooks**: every notebook in `notebooks/` keeps the Open in Colab badge and the `IN_COLAB` auto-detect setup cell, and is committed without outputs.
- **Dependencies in sync**: a new dependency goes into the root `requirements.txt`, and into `backend/requirements.txt` if backend-specific.

## Git conventions

- **Commit messages**: Use conventional commits format: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`
- **Branch naming**: `feature/<name>`, `fix/<name>`, `docs/<name>`

## Engineering discipline & tracking

- **Turn repeated mistakes into executable constraints**: reproduce recurring bugs or review findings and add a targeted automated check (e.g. unit tests for `utilities/pp_class.py` and `preprocessing/`, tracked in `TODO.md`). Reserve prose rules for judgments that cannot be checked reliably.
- **Documentation ownership**: [README.md](README.md) (Documentation ownership) is the only full map of which file owns what; elsewhere, link to it in one line. Update `docs/README.md` when routing changes and the `README.md` Repository Map only when a folder's responsibility changes.

*This file is meant to evolve. Add rules as new patterns emerge.*
