# PROJECT STATUS

Last updated: 2026-12-20

- Current phase: Phase 1 - ML dataset research / power estimator validation (nearly complete)
- Done: Phase 0; pvlib power estimator (ml/inference/power_estimator.py); validation on NREL PVDAQ (see docs/MODEL_EVALUATION.md)
- Key finding: physics shape validated with real irradiance (swing 0.03). Provider irradiance, dust effect and Pakistan climate NOT validated yet.
- Business use confirmed. PVOD dataset is research-only and must not train the production model.
- Pending: weather provider decision (before Phase 3), dust image dataset research (Phase 2 scanner)
- Blocked: none
- Next exact task: scanner research (SC-01/SC-02): find solar panel dust image datasets and check licences
