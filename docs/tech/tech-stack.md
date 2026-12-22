# Tech Stack — Latent

| Technology | Purpose | Where |
| --- | --- | --- |
| Python 3.11+ | Runtime | Whole repo |
| [Pydantic](https://docs.pydantic.dev/) 2.x | Request/response schema contracts | `app/core/schemas.py` |
| [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) | Local HTTP API | `app/Analyze/api.py`, `python3 app/cli.py serve` |
| [HTTPX](https://www.python-httpx.org/) | Needed by the FastAPI test client | `app/tests/` |
| [Ollama](https://ollama.com/) (optional) | Local LLM backend | `experiments/Analysis/Ollama/baseline/`; not used by the app |
| `unittest` | Offline tests | `app/tests/` |

The default backend, `LexiconBaselineBackend`, is deterministic and needs no model download. Planned model work is tracked in [TODO.md](../../TODO.md).
