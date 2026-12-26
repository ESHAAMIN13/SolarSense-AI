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

## Rate limiting (added 2026-12-25)
Failed logins are counted in MongoDB (collection rate_limit_events, one small document per event, deleted by a TTL index after 15 minutes).
- per email + IP: 5 failures per 15 minutes
- per IP: 30 failures per 15 minutes
- per email from any IP: 20 failures per 15 minutes
- registration: 10 tries per IP per hour
The check runs BEFORE the password is looked at, so a correct password is also refused while blocked. The answer is 429 with a Retry-After header
and the same message for known and unknown emails. A successful login clears the email + IP counter. Emails are stored only as a SHA-256 hash.

### IMPORTANT for deployment
The IP address comes from the direct connection. Behind Nginx (or any proxy) every user would look like the proxy's address and the per-IP limits
would hit everybody at once. Set TRUSTED_PROXY_COUNT=1 (number of proxies in front) so that the entry our own proxy added to X-Forwarded-For is used.
Never set it above the real number of proxies: a larger value lets an attacker choose his own address. With TRUSTED_PROXY_COUNT=0 the header is ignored.

Known trade-off: a stranger who knows an email can make 20 failed attempts from many addresses and lock that email for 15 minutes.
