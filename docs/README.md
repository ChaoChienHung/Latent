# Docs

This page maps `docs/` by purpose and routes each feature to its starting documents. Terminology, folder responsibilities, and what each root file owns live in the root [README.md](../README.md). This page is not a file-by-file index.

## Find by task

- Before editing or implementing the core Sentiment & Stance Engine: read [specs/sentiment-stance-engine-spec.md](specs/sentiment-stance-engine-spec.md).
- Before editing legacy pipeline code or notebooks: read [rules/pipeline-rules.md](rules/pipeline-rules.md) and [specs/pipeline-spec.md](specs/pipeline-spec.md).
- Before editing `backend/` or `frontend/`: read [rules/dashboard-rules.md](rules/dashboard-rules.md) and [specs/dashboard-spec.md](specs/dashboard-spec.md).
- To run the pipeline, notebooks, or artifact scripts: follow [workflows/pipeline-workflow.md](workflows/pipeline-workflow.md).
- Before adding a library or changing a model: check [tech/tech-stack.md](tech/tech-stack.md).
- After a change that affects behavior, interfaces, data, workflows, or docs: update the affected spec/rules/workflow above in the same change, then `HANDOFF.md` / `TODO.md` / `REVIEW.md` as needed.

## Feature navigation

| Feature / scope | Main folders | Start reading |
| --- | --- | --- |
| Multi-Dimensional Sentiment & Stance Engine | `latent/`, `eval/`, `tests/`, `docs/specs/` | `specs/sentiment-stance-engine-spec.md`, `TODO.md` |
| Data collection (Arctic Shift, PRAW) — legacy | `data_scrape/` | `specs/pipeline-spec.md`, `tech/tech-stack.md` (Data Sources) |
| Preprocessing & Singlish handling (Stages 1–5) | `preprocessing/`, `utilities/` | `rules/pipeline-rules.md`, `specs/pipeline-spec.md` |
| Modelling: vectors, emotions, clustering (Stages 6–8) | `modelling/` | `specs/pipeline-spec.md`, `tech/tech-stack.md` (Key Models) |
| Search & recommendations (Stage 9) | `search/` | `specs/pipeline-spec.md` |
| Notebooks (local / Colab) | `notebooks/`, `scripts/` | `rules/pipeline-rules.md`, `workflows/pipeline-workflow.md` |
| Dashboard backend API | `backend/` | `specs/dashboard-spec.md`, `rules/dashboard-rules.md` |
| Dashboard frontend | `frontend/` | `specs/dashboard-spec.md`, `rules/dashboard-rules.md` |
| Plots & Streamlit explorer | `artifacts/` | `workflows/pipeline-workflow.md` |
| Agent collaboration | `agents/` | `agents/guardrails.md`, `agents/evals.md` |

## Classification & placement rules

`docs/` is classified by the question a document answers and whether readers must follow it, never by author or audience. Only `specs/`, `rules/`, `workflows/`, `tech/`, and `agents/` exist now; create another folder when it first has content.

| Folder | Answers | Binding | Examples |
| --- | --- | --- | --- |
| `specs/` | How the system works exactly: architecture, schema, data flow, behavior | Descriptive; authoritative | pipeline spec, dashboard spec |
| `rules/` | What must not regress; what to verify before delivery | Must follow | pipeline rules, dashboard rules |
| `workflows/` | How to do one repo task end to end, in order | Follow the steps | pipeline workflow |
| `guide/` | Knowledge for judgment: principles, impact maps, maintenance and troubleshooting notes | Apply with judgment | (none yet) |
| `templates/` | Fill-in templates used inside this repo | Optional; results still follow contracts | (none yet) |
| `design/` | Why it was designed this way: principles, trade-offs, decisions, evolution | Explains; not binding | (none yet) |
| `tech/` | Which technologies are used and how they are implemented now | Descriptive | tech stack |
| `agents/` | Portable agent guardrails, Evals, workflows, failure log | Per file | the one exception folder; see below |

Placement rules:

- **Procedure vs knowledge vs condition**: a fixed end-to-end sequence goes to `workflows/`; judgment principles and impact maps go to `guide/`; conditions the result must satisfy go to `specs/` or `rules/`. Workflows and guides link to specs instead of copying schemas.
- **Spec vs rules**: definitions live only in `specs/` (one topic spec per topic). Each rule states what must not regress and links to the spec section for details.
- **Workflow vs skill**: this repo has no `skills/`; repo-only procedures go to `workflows/`. One procedure has one home.
- **Requirement vs origin**: the requirement lives in `rules/` or `guide/`; how it came about lives in `design/`, linked both ways.
- **Folder READMEs**: `backend/`, `frontend/`, `notebooks/`, and `artifacts/` keep short local setup/usage READMEs; exact contracts stay in `docs/` and are linked from there.
- **`agents/` exception**: it mirrors a portable template pack whose content is reusable across repos, so it stays a separate folder; each file still maps to a purpose (guardrails = rules, workflows = workflow, evals = acceptance, provenance = record). Link to `AGENTS.md` and `rules/` instead of repeating them.

## Maintenance

- Update only documents actually affected; do not maintain a file-by-file index.
- Update this page when routing or classification changes; update the root `README.md` Repository Map only when a folder's responsibility changes.
- Use kebab-case. File names carry their category suffix (`README.md` excepted): `-spec.md`, `-rules.md`, `-workflow.md`, `-guide.md`, `-templates.md`, `-design.md`; cross-topic design docs may start with `design-` instead. `tech/` has no suffix; `agents/` names follow the template pack.
