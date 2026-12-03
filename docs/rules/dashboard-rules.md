# Dashboard Rules — Flask Backend & React Frontend

Must-follow conventions for `backend/` and `frontend/`. Repo-wide invariants live in [../../AGENTS.md](../../AGENTS.md); exact endpoints, data layer, and dataset columns live in [../specs/dashboard-spec.md](../specs/dashboard-spec.md).

## Frontend conventions

- **Framework**: React 19 + Vite 8 + Chakra UI 3
- **Directory**: `frontend/`
- **Styling**: Use Chakra UI components and theme tokens — avoid inline CSS where possible
- **Data layer**: All data flows through `DataProvider` context (`src/data/api.jsx`) — pages consume via `useData()` hook
- **API proxy**: Frontend proxies `/api/*` to Flask on port 5000 via Vite config
- **Charting**: Use Recharts for standard charts, Plotly for interactive/complex plots

## Backend conventions

- **Directory**: `backend/`
- **Single entry point**: `backend/app.py` — all computation happens at startup, endpoints return pre-computed data
- **New endpoints**: Follow the pattern `@app.route('/api/<resource>')` and add to the `/api/all` response if needed
- **Data loading**: All CSV/model loading happens at module level (startup), not per-request
- **CLUSTER_LABELS dict**: Update this when re-clustering produces different groupings

## Verification

- The dashboard expects specific CSV column names — check `backend/app.py` for required columns (summarized in [../specs/dashboard-spec.md](../specs/dashboard-spec.md#datasets)).
- Use `make lint` from root or in `frontend/` to check frontend code quality.
- When an endpoint, route, or page changes, update [../specs/dashboard-spec.md](../specs/dashboard-spec.md) in the same change.
