# Provenance & Failure Log

Record recurring agent pitfalls, failed prompts/experiments, and the durable guardrails created in response.

| Date | Workflow / Change | What was tried / failed | Durable fix / Guardrail |
| --- | --- | --- | --- |
| 2026-12-03 | Docs restructure (portable documentation paradigm) | Docs had drifted from code: `backend/README.md` listed endpoints that do not exist (`/api/overview`, `/api/emotion/summary`, `/api/recommendations/<post_id>`); the API doc said 20 endpoints (19 exist), used old `dashboard/` paths, and omitted the `/recommendations` page | One home per contract: endpoints, routes, and pages live only in `docs/specs/dashboard-spec.md`; `docs/rules/dashboard-rules.md` requires updating it in the same change |

<!-- Append new rows above as workflows evolve. -->
