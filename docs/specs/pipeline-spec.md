# Pipeline Spec — Architecture & Module Layout

How the Latent NLP pipeline is structured: which module implements each stage, and how data flows from scraping to the dashboard. Run order and CLI commands live in [../workflows/pipeline-workflow.md](../workflows/pipeline-workflow.md); dashboard API and dataset columns live in [dashboard-spec.md](dashboard-spec.md); libraries and models live in [../tech/tech-stack.md](../tech/tech-stack.md).

## Architecture & data flow

```
┌────────────────────────────────────────────────────────────────────────┐
│                        DATA COLLECTION                                 │
│  Arctic Shift API (historical archive) ──→ data_scrape/scrape.py       │
│  Reddit API / PRAW (live incremental) ──→ data_scrape/scrape_incremental.py
└───────────────────────────────┬────────────────────────────────────────┘
                                ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     TEXT PREPROCESSING PIPELINE                        │
│  Stage 1: preprocessing/data_cleaning.py (URLs, bots, dedup)           │
│  Stage 2: preprocessing/pos_ner_tagging.py (spaCy POS/NER)             │
│  Stage 3: preprocessing/singlish_normalisation.py (particle regex)     │
│  Stage 4: preprocessing/singlish_to_english.py (lexicon mapping)       │
│  Stage 5: preprocessing/common_normalisation.py (slang, lemmatization) │
└───────────────────────────────┬────────────────────────────────────────┘
                                ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     MODELLING & RETRIEVAL                              │
│  Stage 6: modelling/vector_space_model.py (TF-IDF, BM25, SBERT, Index) │
│  Stage 7: modelling/sentiment_analysis.py (RoBERTa 7-class emotions)   │
│  Stage 8: modelling/clustering.py (SVD, K-Means, t-SNE, keywords)      │
│  Stage 9: search/document_search.py (Hybrid Search + Recommendations)  │
└───────────────────────────────┬────────────────────────────────────────┘
                                ▼
┌────────────────────────────────────────────────────────────────────────┐
│                      ANALYTICS & VISUALIZATION                         │
│  Backend: backend/app.py (Flask REST API serving data & models)        │
│  Frontend: frontend/ (React 19 SPA + Chakra UI 3 + Recharts/Plotly)    │
│  Artifacts: artifacts/ (Analytical plots & Streamlit explorer)         │
└────────────────────────────────────────────────────────────────────────┘
```

Intermediate outputs go to `intermediate_data/` (gitignored); the dashboard reads its runtime CSVs from `backend/data/` and fitted models from `backend/models/` (both gitignored).

## Module layout

File-level map of the pipeline and supporting folders (the root [README.md](../../README.md) Repository Map keeps only folder responsibilities).

```
Latent/
├── data_scrape/                              # Reddit data collection
│   ├── scrape.py                             #   Historical archive scraper (Arctic Shift API)
│   └── scrape_incremental.py                 #   Incremental live scraper (PRAW / Reddit API)
│
├── preprocessing/                            # Python data preprocessing pipeline (Stages 1–5)
│   ├── __init__.py                           #   Exports cleaning & normalizer classes
│   ├── data_cleaning.py                      #   Stage 1: deduplication, schema, bot removal
│   ├── pos_ner_tagging.py                    #   Stage 2: spaCy POS & NER extractors
│   ├── singlish_normalisation.py             #   Stage 3: Singlish particle normalization
│   ├── singlish_to_english.py                #   Stage 4: Dictionary translation to standard English
│   └── common_normalisation.py               #   Stage 5: Slang expansion, emojis, lemmatization
│
├── modelling/                                # Machine learning & NLP models (Stages 6–8)
│   ├── __init__.py                           #   Exports model builders & clusterers
│   ├── vector_space_model.py                 #   Stage 6: TF-IDF, BM25, SBERT, inverted index
│   ├── sentiment_analysis.py                 #   Stage 7: RoBERTa emotion classification
│   ├── clustering.py                         #   Stage 8: SVD, K-Means clustering, t-SNE
│   └── emotion_inference.py                  #   Standalone RoBERTa batch CLI inference
│
├── search/                                   # Document retrieval & recommendations (Stage 9)
│   ├── __init__.py                           #   Exports CentroidTreeSearch & SearchEngine
│   └── document_search.py                    #   Stage 9: Hybrid multi-metric search & recs
│
├── notebooks/                                # Dual-environment Jupyter notebooks (Local / Colab)
│   ├── README.md                             #   Notebook guide & per-stage notebook table
│   ├── Stage_0_Introduction.ipynb … Stage_9_Document_Search.ipynb
│   └── Appendix_1_Sentiment_Benchmark.ipynb  #   Appendix: Zero-shot & benchmark evaluation
│
├── backend/                                  # Flask REST API server
│   ├── app.py                                #   API endpoints & pre-computed analytics
│   ├── pyproject.toml                        #   Python project metadata (uv)
│   ├── requirements.txt                      #   Backend Python dependencies
│   ├── Makefile                              #   Backend-specific commands
│   ├── data/                                 #   Runtime CSV datasets (gitignored)
│   └── models/                               #   Fitted ML models (.joblib) (gitignored)
│
├── frontend/                                 # React 19 SPA dashboard
│   ├── index.html                            #   HTML entry point
│   ├── package.json                          #   NPM dependencies (Chakra UI, Recharts, Plotly)
│   ├── vite.config.js                        #   Vite config (API proxy to :5000)
│   ├── public/                               #   Static assets (favicon)
│   └── src/                                  #   Components, pages, context, and styles
│
├── artifacts/                                # Output generation & exploratory tools
│   ├── README.md                             #   Artifacts guide
│   ├── emotion_dashboard.py                  #   Streamlit interactive emotion explorer
│   ├── plot_emotion_summary.py               #   Publication-ready chart generator
│   └── emotion_plots/                        #   Saved plot figures (.gitkeep)
│
├── utilities/                                # Shared lingual dictionaries & helpers
│   ├── pp_class.py                           #   RedditPreprocessor class
│   ├── singlish_dictionary.json              #   Singlish → English dictionary
│   ├── singlish_regex_to_text.txt            #   Regex normalization patterns
│   └── slang_dictionary.csv                  #   Internet slang & abbreviations
│
└── scripts/                                  # Repository maintenance
    └── convert_notebooks.py                  #   Notebook sanitizer & dual-setup validator
```

Each notebook stage mirrors the module of the same stage number; the per-notebook table lives in [../../notebooks/README.md](../../notebooks/README.md).
