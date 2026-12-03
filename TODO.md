# TODO

> Latent: Singapore Reddit NLP Pipeline — self-refinement of the CS5246 Text Mining (NUS) group project.
> Unfinished and long-term tasks; completed roadmap phases are kept at the bottom for reference.

## Task rules

- Write one task per checkbox with a clear outcome and acceptance criteria.
- Record scope and dependencies only when they affect implementation.
- Keep long-term ideas here until they are accepted, rejected, or completed.

## Task classification

- `P0..P4` describe importance and impact, not implementation cost.
- `Agent-friendly`: clear rules and acceptance; can be delegated with little confirmation.
- `Author-driven`: depends on the owner's judgment, taste, naming, direction, or writing intent.
- Quick test: if the core is "build it", it leans Agent-friendly; if the core is "decide what it should be or say", it leans Author-driven. High priority does not imply Author-driven.

## Agent-friendly

_First four items carried over from roadmap Phase 5: Future Enhancements._

- [ ] P1 — Add automated unit tests for `utilities/pp_class.py` and `preprocessing`
  - **Scope:** new `tests/` folder; small golden fixtures, no network or GPU.
  - **Acceptance:** one command runs the tests and is added to `AGENTS.md` Commands and `docs/agents/evals.md`.
- [ ] P2 — Add CLI unified pipeline runner (`python -m pipeline.run_all`)
  - **Acceptance:** runs Stages 1–9 in the order of `docs/workflows/pipeline-workflow.md`; the workflow doc is updated to use it.
- [ ] P3 — Add Docker / Devcontainer configuration for one-click setup
  - **Acceptance:** `make install` + `make dev` work inside the container.
- [ ] P3 — Implement incremental caching for BERT embeddings
  - **Acceptance:** re-running Stage 6 on unchanged posts skips re-encoding.
- [ ] P2 — Document the `Recommendations` page (`frontend/src/pages/Recommendations.jsx`) in `docs/specs/dashboard-spec.md`
  - **Context:** the page and its `/recommendations` route exist but the spec only lists them; no backend endpoint is documented for it.
  - **Acceptance:** spec describes what the page shows and which data it uses.

## Author-driven

- [ ] P2 — Decide the canonical number of topic clusters
  - **Decision needed:** `docs/tech/tech-stack.md` and `docs/specs/dashboard-spec.md` say K-Means k=20 (20 topics, `tfidf_cluster` 0–19), while the pipeline workflow example runs `modelling.clustering --k 7`.
  - **Acceptance:** one value (or the rule for choosing it) is stated in the spec; the workflow example and `CLUSTER_LABELS` agree.

## Discussion

- None.

## Completed

### Phase 1: Repository Restructuring & Attribution ✅

- [x] Initialize Git repository
- [x] Add comprehensive `.gitignore` (ignore intermediate CSVs, .npz, .npy, .joblib, node_modules)
- [x] Create `TODO.md` task tracker
- [x] Create `tech/STACK.md` (now `docs/tech/tech-stack.md`) tech stack reference (30+ technologies)
- [x] Rewrite `README.md` with NUS CS5246 attribution (collaborators: Hawayo, Cindy Chin, Wkkuu)
- [x] Remove legacy intermediate files and static emotion PNGs from git
- [x] Add MIT `LICENSE`

### Phase 2: Notebook & Python Pipeline Organization ✅

- [x] Unify notebooks into a single flat `notebooks/` directory
- [x] Strip all notebook outputs before commit to keep repository lightweight
- [x] Add dual-environment auto-detection (`IN_COLAB`) and "Open in Colab" badge to all notebooks
- [x] Create modular Python scripts for all pipeline stages:
  - [x] `preprocessing/data_cleaning.py` (Stage 1)
  - [x] `preprocessing/pos_ner_tagging.py` (Stage 2)
  - [x] `preprocessing/singlish_normalisation.py` (Stage 3)
  - [x] `preprocessing/singlish_to_english.py` (Stage 4)
  - [x] `preprocessing/common_normalisation.py` (Stage 5)
  - [x] `modelling/vector_space_model.py` (Stage 6)
  - [x] `modelling/sentiment_analysis.py` (Stage 7)
  - [x] `modelling/clustering.py` (Stage 8)
  - [x] `modelling/emotion_inference.py` (CLI inference)
  - [x] `search/document_search.py` (Stage 9)
- [x] Provide clean `__init__.py` exports for `preprocessing/`, `modelling/`, and `search/`

### Phase 3: Dashboard & Full-Stack Architecture Split ✅

- [x] Decouple `dashboard-ui/` into independent `backend/` and `frontend/` services
- [x] `backend/`: Flask 3.0 REST API serving pre-computed models, topic clusters, emotions, and search
- [x] `frontend/`: React 19 SPA with Chakra UI 3, Recharts, Plotly, and Vite 8 dev proxy
- [x] Update paths in `backend/app.py` using `Path(__file__).resolve().parent`
- [x] Rename `sentiment_plots/` to `artifacts/` for general output storage
- [x] Add root `Makefile` for full-stack commands (`make install`, `make dev`, `make backend`, `make frontend`)

### Phase 4: Data & Utilities Maintenance ✅

- [x] Keep hand-curated linguistic resources intact: `utilities/singlish_dictionary.json`, `utilities/slang_dictionary.csv`
- [x] Maintain `utilities/pp_class.py` for canonical preprocessing
- [x] Ensure `.gitkeep` for runtime folders (`backend/data/`, `backend/models/`, `artifacts/emotion_plots/`)
- [x] Top-level `requirements.txt` and `backend/requirements.txt` synced

---

*Last updated: 2026-12-03*
