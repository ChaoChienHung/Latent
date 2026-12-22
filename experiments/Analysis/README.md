# Analysis

Turns one text into all five dimensions.

- **Input**: an `AnalysisRequest` from [`app/core/schemas.py`](../../app/core/schemas.py).
- **Output**: an `AnalysisResult`, as JSON.
- **Judged by**: macro-F1 per dimension, then ECE and Brier score.

| Family | Description |
| --- | --- |
| [`Ollama/`](Ollama/README.md) | A local language model that answers in JSON |
| `Lexicon/` | Word lists and rules; its code is in the [app](../../app/Analyze/README.md) |
