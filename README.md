# Latent — Singapore Reddit NLP Analytics Pipeline

> **A self-refinement of the CS5246 Text Mining course project from the National University of Singapore (NUS).**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![React 19](https://img.shields.io/badge/React-19-61dafb.svg)](https://react.dev/)
[![Vite 8](https://img.shields.io/badge/Vite-8-646cff.svg)](https://vitejs.dev/)
[![Flask](https://img.shields.io/badge/Flask-3.0-black.svg)](https://flask.palletsprojects.com/)

---

## 🏫 Origins & Acknowledgements

This project originated as the **CS5246 Text Mining** final project at the **National University of Singapore (NUS)**. The original collaborators were:

- **[Hawayo](https://github.com/Hawayo)**
- **[Cindy Chin](https://github.com/cindychin)**
- **[Wkkuu](https://github.com/wkkuu)**

Latent represents a **self-refinement** by the author, transforming the academic project into a modular, production-ready NLP system:
- **Clean modular architecture**: Pipeline stages refactored into dedicated Python packages (`preprocessing/`, `modelling/`, `search/`).
- **Dual execution modes**: Unified interactive notebooks with auto-detection for both **local environments** (custom GPU/CPU) and **Google Colab** (free T4 GPU).
- **Separated Full-Stack Dashboard**: Decoupled Flask REST API (`backend/`) and modern React 19 SPA (`frontend/`).
- **Centralized Artifacts**: Standardized outputs, analytical plot generation, and exploratory Streamlit tools in `artifacts/`.
- **Comprehensive Documentation**: Complete tech stack references, architecture maps, and reproducibility guides.

---

## 📖 What This Project Does

Latent analyzes **posts and comments from r/Singapore** to surface public opinions, trending topics, sentiment patterns, and community engagement dynamics. Raw social media text is processed through a **structured 10-stage NLP pipeline** — from scraping to search and recommendation.

### Key Capabilities

| Capability | Description |
|---|---|
| 🕸️ **Data Scraping** | Historical archive extraction (Arctic Shift API) + live incremental scraping (PRAW) |
| 🧹 **Data Cleaning** | URL/bot/noise filtering, deduplication, schema canonicalization |
| 🏷️ **POS & NER Tagging** | Linguistic annotation using spaCy (`en_core_web_sm`) |
| 🇸🇬 **Singlish Handling** | Custom regex particle normalization and dictionary-based English translation |
| 🔤 **Text Normalisation** | Slang expansion, emoji translation, contraction resolution, lemmatization |
| 📐 **Vector Space Models** | TF-IDF matrices, BM25Okapi retrieval indices, and Sentence-BERT embeddings |
| 😊 **Emotion Analysis** | 7-class emotion classification via RoBERTa (`anger`, `disgust`, `fear`, `joy`, `neutral`, `sadness`, `surprise`) |
| 📊 **Topic Clustering** | SVD dimensionality reduction, Silhouette-optimized K-Means clustering, and t-SNE |
| 🔍 **Document Search** | Hybrid multi-metric search (TF-IDF + BM25 + SBERT) with Centroid Tree search |
| 📈 **Analytics Dashboard** | Decoupled full-stack React SPA with 20+ interactive visualizations and REST API |

---

## 🚀 Quick start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+** and **npm**
- **uv** (optional, recommended for fast Python package resolution)

### Full-stack dev server

```bash
# 1. Clone repository
git clone https://github.com/ChaoChienHung/Latent.git
cd Latent

# 2. Install all dependencies (backend + frontend)
make install

# 3. Start backend and frontend concurrently
make dev
```

Visit **http://localhost:5173** to view the interactive dashboard. The dashboard needs generated data in `backend/data/` and `backend/models/` (gitignored) — produce them with the [pipeline workflow](docs/workflows/pipeline-workflow.md).

---

## 📚 Terminology

Shared vocabulary for humans and agents (exact schemas live in `docs/specs/`):

- **Stage (0–9)**: One step of the NLP pipeline, from scraping/cleaning (1) to document search (9). Each stage has a Python module and a matching notebook `notebooks/Stage_<n>_*.ipynb`; Stage 0 is the introduction notebook. Mapping: [docs/specs/pipeline-spec.md](docs/specs/pipeline-spec.md).
- **Singlish normalisation**: Stages 3–4 — regex particle normalization, then dictionary-based translation to standard English using the hand-curated `utilities/` dictionaries.
- **PostVault**: The main processed post dataset (`backend/data/PostVault.csv`) that powers the dashboard; the emotion CSV extends it with RoBERTa predictions.
- **Topic cluster**: A TF-IDF + K-Means group of posts (`tfidf_cluster` column), mapped to a human-readable label by `CLUSTER_LABELS` in `backend/app.py`.
- **Emotion classes**: The 7 RoBERTa labels — `anger`, `disgust`, `fear`, `joy`, `neutral`, `sadness`, `surprise`.
- **Hybrid search**: Ranking documents with TF-IDF cosine, BM25Okapi, and Sentence-BERT scores; Centroid Tree search is a hierarchical k-means centroid tree for approximate nearest-neighbour lookup (`search/document_search.py`).
- **Dual-environment notebook**: A notebook whose setup cell auto-detects local Jupyter vs Google Colab (`IN_COLAB`).
- **Artifacts**: Generated plots and exploratory tools in `artifacts/` (not to be confused with gitignored data/model files).

---

## 📂 Repository Map

Folder-level map; the file-level module layout lives in [docs/specs/pipeline-spec.md](docs/specs/pipeline-spec.md#module-layout).

```text
Latent/
├── data_scrape/        # Reddit data collection (Arctic Shift archive + PRAW incremental)
├── preprocessing/      # Pipeline Stages 1–5: cleaning, POS/NER, Singlish handling, normalisation
├── modelling/          # Pipeline Stages 6–8: TF-IDF/BM25/SBERT, RoBERTa emotions, clustering
├── search/             # Pipeline Stage 9: hybrid search & recommendations
├── notebooks/          # Dual-environment (Local / Colab) stage notebooks + appendix benchmark
├── utilities/          # Shared helpers (RedditPreprocessor) + hand-curated Singlish/slang dictionaries
├── backend/            # Flask REST API (app.py); data/ and models/ are generated and gitignored
├── frontend/           # React 19 SPA dashboard (Vite 8, Chakra UI 3, Recharts, Plotly)
├── artifacts/          # Analytical plot generator, Streamlit explorer, saved plots
├── scripts/            # Repository maintenance (notebook sanitizer & validator)
├── docs/               # specs/, rules/, workflows/, tech/, agents/
│   ├── agents/         # Portable agent pack: guardrails, failure log, Evals, workflows
│   └── README.md       # docs/ classification, placement rules, and feature navigation
│
├── Makefile            # Root automation (make install / dev / backend / frontend / build / lint)
├── requirements.txt    # Top-level pipeline Python dependencies
├── LICENSE             # MIT License
├── AGENTS.md           # Root agent instructions and repo-wide invariants
├── HANDOFF.md          # Latest stopping point for agent handoff
├── TODO.md             # Unfinished and long-term tasks
├── REVIEW.md           # Completed work awaiting human review
└── README.md           # Project entry point and everyday workflow (this file)
```

`intermediate_data/` (pipeline intermediates) is created locally and gitignored.

---

## 🏃 Everyday workflow

Latent analyzes posts through a 10-stage pipeline — data collection → text preprocessing (Stages 1–5) → modelling & retrieval (Stages 6–9) → analytics & visualization (Flask backend, React frontend, `artifacts/`). Architecture diagram: [docs/specs/pipeline-spec.md](docs/specs/pipeline-spec.md).

1. Run the pipeline via **modular Python scripts** or **dual-environment notebooks** ([docs/workflows/pipeline-workflow.md](docs/workflows/pipeline-workflow.md)).
2. Place generated CSVs into `backend/data/` and fitted models into `backend/models/`.
3. Start the dashboard (`make dev`) and verify the affected pages at http://localhost:5173.
4. Regenerate plots in `artifacts/` if emotion outputs changed.

### Common commands

```bash
make install    # Install backend (uv or pip) + frontend (npm) dependencies
make dev        # Start backend and frontend concurrently
make backend    # Start backend only (Flask on port 5000)
make frontend   # Start frontend only (Vite on port 5173)
make build      # Build frontend production bundle
make lint       # Run frontend linter
```

For the full stage-by-stage commands, notebook setup, and artifact generation, see [docs/workflows/pipeline-workflow.md](docs/workflows/pipeline-workflow.md). Dashboard pages, API endpoints, and dataset columns: [docs/specs/dashboard-spec.md](docs/specs/dashboard-spec.md). Data sources and models: [docs/tech/tech-stack.md](docs/tech/tech-stack.md).

---

## 🗂️ Documentation ownership

This is the only full map of which file owns what; other files link here in one line instead of copying it. `docs/` internal classification lives in [docs/README.md](docs/README.md).

- **Project and documentation entry points**
  - `README.md`: Shared entry point (overview, quick start, terminology, repository map, everyday workflow, this map).
  - [docs/README.md](docs/README.md): `docs/` classification, placement rules, and feature-to-doc navigation.
  - Folder READMEs: [backend/README.md](backend/README.md), [frontend/README.md](frontend/README.md), [notebooks/README.md](notebooks/README.md), [artifacts/README.md](artifacts/README.md) — local setup and usage for that folder; they link to `docs/` for contracts.

- **Agent guidance and detailed docs**
  - [AGENTS.md](AGENTS.md): Agent essentials, repo-wide invariants, git conventions, and entry points.
  - Subsystem contracts: [docs/rules/pipeline-rules.md](docs/rules/pipeline-rules.md) (Python + notebooks), [docs/rules/dashboard-rules.md](docs/rules/dashboard-rules.md) (backend + frontend).
  - [docs/agents/](docs/agents/): Portable agent pack (guardrails, provenance, Evals, workflows).
  - [docs/specs/](docs/specs/): Pipeline architecture and module layout; dashboard API, frontend, and datasets.
  - [docs/workflows/](docs/workflows/): Running the pipeline, notebooks, and artifacts.
  - [docs/tech/](docs/tech/): Tech stack, models, and data sources.

- **Work tracking**
  - [HANDOFF.md](HANDOFF.md): Latest stopping point.
  - [TODO.md](TODO.md): Unfinished and long-term tasks (plus completed roadmap phases).
  - [REVIEW.md](REVIEW.md): Completed work awaiting human review.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
