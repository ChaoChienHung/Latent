# Pipeline Workflow — Running the NLP Pipeline

End-to-end steps to run the Latent pipeline, from scraping to search, and to regenerate the analysis artifacts. Module responsibilities and data flow live in [../specs/pipeline-spec.md](../specs/pipeline-spec.md); rules for editing pipeline code live in [../rules/pipeline-rules.md](../rules/pipeline-rules.md).

You can run the NLP pipeline either via **Python scripts** or via **Jupyter notebooks**.

## Method 1: Modular Python scripts

Run the pipeline stages sequentially from the repository root:

```bash
# 1. Scrape raw data
python data_scrape/scrape.py --subreddit singapore --year 2025

# 2. Clean raw posts and comments
python -m preprocessing.data_cleaning --input-dir data_scrape/data --output-dir intermediate_data

# 3. POS & NER tagging
python -m preprocessing.pos_ner_tagging --input intermediate_data/cleaned_posts.csv --output intermediate_data/pos_posts.csv --pos --ner

# 4. Singlish normalization
python -m preprocessing.singlish_normalisation --input intermediate_data/cleaned_posts.csv --output intermediate_data/singlish_norm_posts.csv

# 5. Singlish to English translation
python -m preprocessing.singlish_to_english --input intermediate_data/singlish_norm_posts.csv --output intermediate_data/translated_posts.csv

# 6. Common text normalization & lemmatization
python -m preprocessing.common_normalisation --input intermediate_data/translated_posts.csv --output intermediate_data/fully_normalized_posts.csv

# 7. Build Vector Space Models (TF-IDF, BM25, SBERT)
python -m modelling.vector_space_model --posts intermediate_data/fully_normalized_posts.csv --output-dir data/ --with-sbert

# 8. Emotion Classification
python -m modelling.sentiment_analysis --input data/PostVault.csv --output intermediate_data/posts_with_emotions.csv

# 9. Topic Clustering
python -m modelling.clustering --matrix data/vector_database/tfidf_fulltext.npz --k 7 --output-labels intermediate_data/cluster_labels.npy

# 10. Document Search & Recommendation
python -m search.document_search --query "cost of living in Singapore"
```

Then copy the dashboard's runtime CSVs into `backend/data/` and fitted models into `backend/models/` (file names and required columns: [../specs/dashboard-spec.md](../specs/dashboard-spec.md#datasets)). If re-clustering changes the groupings, update `CLUSTER_LABELS` in `backend/app.py`.

## Method 2: Dual-environment notebooks

All notebooks in [`notebooks/`](../../notebooks/) run on both your **local machine** and **Google Colab**:

- **Local Machine**: Run `jupyter notebook notebooks/` — the environment detector configures local file paths automatically.
- **Google Colab**: Click the **"Open In Colab"** badge at the top of any notebook. The startup cell automatically mounts Google Drive, pulls the latest code, and installs all dependencies on a free GPU runtime.

Setup details per environment: [../../notebooks/README.md](../../notebooks/README.md).

## Artifacts & exploratory analysis

The `artifacts/` folder hosts generated analysis outputs and exploratory tools:

```bash
# Generate analytical plots
python artifacts/plot_emotion_summary.py \
  --input backend/data/stopword_lemmatized_posts_0_labels_w_emot.csv \
  --output-dir artifacts/emotion_plots

# Launch interactive Streamlit explorer
streamlit run artifacts/emotion_dashboard.py
```
