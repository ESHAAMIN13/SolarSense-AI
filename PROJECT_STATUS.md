# PROJECT STATUS

Last updated: 2026-12-21

- Current phase: Phase 4 - Backend foundation (core done), next Phase 5 - Frontend foundation
- Tests: 58 unit tests pass, plus 2 real-database tests (run on purpose, see backend/tests/integration)
- Done:
  - Phase 0 scaffold, rules, ADRs
  - Phase 1 power estimator (pvlib), validated on NREL PVDAQ data (docs/MODEL_EVALUATION.md)
  - Phase 2 research: dust image datasets and licences (docs/DATASET_DOCUMENTATION.md), own-photo log template
  - Phase 4: FastAPI, MongoDB Atlas, register/login (Argon2id + JWT), refresh tokens (HttpOnly cookie, rotation, reuse detection),
    solar systems CRUD with per-user isolation, power estimate endpoint (docs/API_DOCUMENTATION.md, docs/AUTHENTICATION_DESIGN.md)
- Not validated yet: weather provider irradiance, dust to power-loss relation, Pakistan climate. Estimates are labelled as estimates.
- Business use confirmed. PVOD dataset is research-only and must not train the production model.
- Pending (backend): login rate limiting, email verification and password reset, roles/admin, weather provider (needs a commercial
  plan decision), scanner/image upload endpoint, background jobs, Docker, production deployment settings
- Pending (data): own panel photos with daily kWh (ml/data_collection/PHOTO_LOG_README.md)
- Blocked: none
- Next exact task: Phase 5 step 1 - check Node.js, create the React + Vite app in frontend/
