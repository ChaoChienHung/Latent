# Latent Backend API

Flask REST API providing analytical, clustering, emotion, and search endpoints for the Latent dashboard.

## 🛠️ Overview

- **Server**: Flask 3.0 + Flask-CORS
- **NLP Models**: Pre-loaded BM25Okapi, TF-IDF vectorizers, and RoBERTa emotion probability aggregations.
- **Port**: Runs on `http://127.0.0.1:5000` (proxied by the frontend Vite server).

## 📁 Directory Structure

```text
backend/
├── app.py                # Flask API server & endpoints
├── data/                 # Runtime CSV datasets (gitignored)
├── models/               # Serialized model artifacts (gitignored)
├── pyproject.toml        # uv package configuration
├── requirements.txt      # pip requirements
└── Makefile              # Backend lifecycle targets
```

## 🚀 Getting Started

### Using uv
```bash
cd backend
uv sync
uv run python app.py
```

### Using pip
```bash
cd backend
pip install -r requirements.txt
python app.py
```

## 📡 API Endpoints

See [`docs/specs/dashboard-spec.md`](../docs/specs/dashboard-spec.md#api-endpoints) (formerly `backend/documentation.md`) for complete details on the 19 available endpoints. Highlights:
- `GET /api/all` — All data in a single response (used by the frontend on load)
- `GET /api/global-stats` — High-level summary metrics
- `GET /api/timeline` — Post volume per month by topic cluster
- `GET /api/topics` — K-Means topic clusters
- `GET /api/topics/<id>` — Topic deep dive: keywords, top and controversial posts
- `GET /api/emotion` — 7-class emotion analysis
- `GET /api/search?q=<query>&method=bm25|tfidf&k=<n>` — Search query execution

Backend conventions: [`docs/rules/dashboard-rules.md`](../docs/rules/dashboard-rules.md).
