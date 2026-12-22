# REVIEW

## Awaiting review

- [ ] Split the repository into `experiments/` and `app/`
  - **Delivered:** The `latent/` package became `app/` (CLI, API, engine, schemas, the word-list pipeline); evaluation moved to `experiments/`; the Ollama backend became an experiment variant that fails instead of silently falling back.
  - **Evidence:** All 20 seed analyses and all F1, ECE, and Brier values are identical to before; tests pass; the API answers `/health` and `/v1/analyze`.
  - **Review focus:** the new command names, and removing the `--backend ollama` option from the app.
