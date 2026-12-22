# Analyze

Judges a text on five dimensions: stance toward a target, valence, arousal, substance, and sarcasm. The input and output schema is in the [engine spec](../../docs/specs/sentiment-stance-engine-spec.md).

```sh
python3 app/cli.py analyze --text "..." --target "..." --json
python3 app/cli.py analyze-batch --input items.jsonl --output results.jsonl
python3 app/cli.py serve --port 8100
```

- **Pipeline**: word lists and rules ([pipeline.json](pipeline/pipeline.json)), the baseline every candidate must beat.
- **In Python**: `LatentEngine` in [`engine.py`](engine.py); the HTTP service is in [`api.py`](api.py).
