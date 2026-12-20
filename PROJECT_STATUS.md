# PROJECT STATUS

Last updated: 2026-12-20

- Current phase: Phase 4 - Backend foundation (in progress)
- Done:
  - Phase 0 scaffold, rules, ADRs
  - Phase 1 power estimator (pvlib) and validation (see docs/MODEL_EVALUATION.md)
  - Phase 2 scanner dataset research and own-photo log template
  - Phase 4: FastAPI skeleton, MongoDB Atlas connection, /health and /health/db
  - Phase 4: user registration, login (Argon2id + JWT access token), GET /users/me, 15 tests passing
- Not validated yet: weather provider irradiance, dust to power-loss relation, Pakistan climate
- Business use confirmed. PVOD dataset is research-only and must not train the production model.
- Pending: refresh tokens (HttpOnly cookie, rotation), solar systems with per-user ownership and an isolation test, weather provider decision, scanner model (needs own photos)
- Blocked: none
- Next exact task: solar systems module (create/list/get/update/delete) with user_id ownership checks and a test that user A cannot read user B's data
