# Development Rules (apply to every human and AI contributor)

1. No random features. Implement only approved requirements.
2. No unnecessary rewrites. Preserve working code.
3. No fake data, no fake accuracy. Report only real test results.
4. No hardcoded secrets. Use .env.
5. No shared private data. Enforce user isolation on every query.
6. No untested phases. Each phase needs test proof.
7. No duplicate code. Reuse components and services.
8. No breaking API or database changes without documented approval.
9. No incomplete handoff. Update progress docs before finishing.
10. Prefer free/open-source, but check licences. This is a BUSINESS project:
    - Ultralytics YOLO (AGPL-3.0) is not allowed without owner approval.
    - PVOD dataset is research-only, so it must not be used in the production model.
    - Open-Meteo free API is non-commercial only. A commercial weather provider must be chosen before production.
    - Nominatim public server: max 1 request per second for the whole app, custom User-Agent, cache results.
11. Every dataset must be recorded in docs/DATASET_DOCUMENTATION.md with source, licence and commercial-use verdict.
12. Commit to Git after every completed step or phase.
