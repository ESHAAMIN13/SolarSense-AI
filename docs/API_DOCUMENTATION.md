# API Documentation (backend, version 0.1.0)

Base path: /api/v1. Interactive docs while the server runs: /docs. All bodies are JSON.
Protected endpoints need the header `Authorization: Bearer <access_token>`.

| Method | Path | Auth | Purpose | Main errors |
|---|---|---|---|---|
| GET | /health | no | Server is alive | |
| GET | /health/db | no | Database answers (no details are leaked) | 503 |
| POST | /auth/register | no | Create account (email, password min 10, full_name optional) | 409 email taken, 422 |
| POST | /auth/login | no | Returns access_token, sets HttpOnly refresh cookie | 401 (same message for unknown email and wrong password) |
| POST | /auth/refresh | cookie | Rotates refresh token, returns new access_token | 401 (cookie is also cleared) |
| POST | /auth/logout | cookie | Revokes the refresh token chain, clears cookie | always 204 |
| GET | /users/me | yes | Own profile | 401 |
| POST | /solar-systems | yes | Create a system (max 50 per user) | 409 limit, 422 |
| GET | /solar-systems | yes | List own systems, newest first | 401 |
| GET | /solar-systems/{id} | yes | One own system | 404 |
| PATCH | /solar-systems/{id} | yes | Change fields of own system (at least one field) | 404, 422 |
| DELETE | /solar-systems/{id} | yes | Delete own system | 404 |
| GET | /solar-systems/{id}/estimate | yes | Physics ESTIMATE for one day (query: date, cloud_cover_pct, temp_air_c, wind_ms, soiling_loss_pct, system_losses_pct) | 404, 422 |

Rules:
- A system that does not exist, is not yours, or has a malformed id always gives the same 404.
- Unknown fields in request bodies are rejected (422). The owner (user_id) can never be set by the client.
- The estimate response always carries is_estimate=true, measured=false, calibrated=false, model_version, assumptions and limitations.
- Passwords and password hashes are never returned.
