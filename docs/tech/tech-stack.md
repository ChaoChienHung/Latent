# Tech Stack — Latent

| Technology | Purpose | Where |
| --- | --- | --- |
| Python 3.11+ | Runtime | Whole repo |
| [Pydantic](https://docs.pydantic.dev/) 2.x | Request/response schema contracts | `latent/schemas.py` |
| [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/) | Local HTTP API | `latent/api.py`, `python3 -m latent serve` |
| [HTTPX](https://www.python-httpx.org/) | Needed by the FastAPI test client | `tests/` |
| [Ollama](https://ollama.com/) (optional) | Local LLM backend | `OllamaBackend` in `latent/backend.py` |
| `unittest` | Offline tests | `tests/` |

The default backend, `LexiconBaselineBackend`, is deterministic and needs no model download. Planned model work is tracked in [TODO.md](../../TODO.md).
