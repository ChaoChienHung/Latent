# Analyze

Takes one text and returns the analysis defined in the [engine spec](../../../docs/specs/sentiment-stance-engine-spec.md).

| Candidate | Pipeline | Status |
| --- | --- | --- |
| `app` | The pipeline in use: word lists and rules | Run on `seed_v1`: stance F1 0.922, valence 0.922, arousal 1.000, substance 0.852, sarcasm 1.000 |
| `ollama/` | One local language model for all five dimensions | Not run yet; needs an Ollama server |

`seed_v1` has only 20 examples and the word lists were written alongside them, so these scores say little about new texts.
