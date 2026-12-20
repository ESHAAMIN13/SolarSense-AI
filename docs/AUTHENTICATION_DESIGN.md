# Authentication Design

## Passwords
Argon2id (argon2-cffi defaults), hashed off the event loop. Minimum 10, maximum 128 characters.
Login uses the same 401 message and a dummy hash check for unknown emails (no account enumeration, similar timing).

## Access token
JWT (HS256), 15 minutes, claims: sub (user id), type=access, iat, exp. Sent in the Authorization header.
The server refuses to start outside development with the default or a short (<32) JWT_SECRET_KEY.

## Refresh token
- Random opaque string (not a JWT), 7 days, stored in an HttpOnly cookie named refresh_token.
- Cookie: Path=/api/v1/auth, SameSite=Strict, Secure everywhere except development.
- Only the SHA-256 hash is stored in MongoDB (collection refresh_tokens). MongoDB deletes expired documents (TTL index).
- Rotation: every refresh marks the old token as used and issues a new one in the same family.
- Reuse detection: a used token that comes back revokes the whole family (the user must log in again).
- Logout revokes the family and clears the cookie.

## Frontend rules
- Call the API with fetch credentials: "include" (otherwise the browser does not send the cookie).
- Keep the access token in memory only (not localStorage). Get a new one with POST /auth/refresh on page load and after a 401.
- Send only ONE refresh request at a time (two tabs refreshing with the same token can trigger reuse detection).
- In production the frontend and the API must be on the same site (for example app.example.com and api.example.com) because the cookie is SameSite=Strict. CORS_ORIGINS must list the exact frontend origin.

## Authorization
JWT only proves identity. Every query on user-owned data is filtered by user_id in the repository layer.
Tested with in-memory tests and with a real MongoDB test database (backend/tests/integration, see its header for how to run).

## Not done yet (see PROJECT_STATUS.md)
Login rate limiting, email verification, password reset, role-based admin endpoints, audit log, HTTPS/HSTS setup.
