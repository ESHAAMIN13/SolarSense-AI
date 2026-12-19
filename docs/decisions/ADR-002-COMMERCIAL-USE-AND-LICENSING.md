# ADR-002 Commercial Use and Data Licensing

Status: Accepted (2026-12-19). Owner confirmed this project is for BUSINESS use.

## Findings
1. PVOD dataset: data is for scientific research only. It cannot train the production model without the authors' permission.
2. Open-Meteo free API is non-commercial only. Commercial use needs a paid plan or a self-hosted instance.
3. Nominatim public server: max 1 request/second for the whole app, custom User-Agent, attribution, caching.

## Decisions
- The production power estimate comes from pvlib (physics model).
- ML is only a correction layer, trained only on data we are allowed to use commercially (our own measured data from consenting users, or datasets whose licence allows commercial use).
- Weather provider for production must be chosen before Phase 3 (Open-Meteo paid plan, self-hosted Open-Meteo, or another provider). Check current pricing and terms at decision time.
- Plan a paid or self-hosted geocoder before the user base grows.
