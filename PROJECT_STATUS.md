# PROJECT STATUS

Last updated: 2026-12-25

- Current phase: Phases 4 to 6 core done (backend, frontend, readings and calibration). Phase 8 (security) started.
- Tests: backend 93 unit tests + 4 real-database tests (run on purpose, see backend/tests/integration), frontend 74 tests.
- Done:
  - Phase 0 scaffold, rules, ADRs
  - Phase 1 power estimator (pvlib), validated on NREL PVDAQ data (docs/MODEL_EVALUATION.md)
  - Phase 2 research: dust image datasets and licences (docs/DATASET_DOCUMENTATION.md), own-photo log template
  - Backend: auth (Argon2id, JWT, refresh cookie with rotation), solar systems with per-user isolation, power estimate,
    real daily readings and calibration (incl. measured dust effect), login and registration rate limiting
  - Frontend: login, register, dashboard, solar system page with estimate, readings and calibration card
- Not validated yet: weather provider irradiance, dust to power-loss relation on real users' data, Pakistan climate.
  Estimates are labelled as estimates; calibration is labelled rough until 10 sunny days.
- Business use confirmed. PVOD dataset is research-only and must not train the production model.
- Pending (before a public launch): email verification and password reset, roles/admin and an audit log, account deletion and data export,
  HTTPS, backups and restore test, Docker + Nginx deployment (TRUSTED_PROXY_COUNT=1), monitoring, a commercial weather provider decision
- Pending (product): use the calibration inside the estimate, weather provider integration, scanner (needs own panel photos), notifications, PDF reports
- Blocked: none
- Next exact task: choose between (a) using the calibration in the estimate and a "clean now?" advice, (b) email verification and password reset,
  (c) Docker + deployment preparation
