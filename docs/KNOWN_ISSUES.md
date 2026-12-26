
## Validation finding (2026-12-19)
- PVDAQ systems from pvoutput.org have self-reported capacity/tilt/azimuth. Batch validation on 7 systems gave implied system loss from -41% to +16% (median -6%). Negative values are physically impossible for clean panels, so the metadata is unreliable.
- DECISION: do NOT set default system losses from pvoutput.org systems. system_losses_pct stays a visible parameter (temporary default 14%, which already includes a 2% soiling allowance, so avoid double counting with dust loss).
- PRODUCT RULE: estimates must be calibrated per system from its own measured data, and shown to users as a range until calibrated.
- NEXT: validate physics on NREL research systems (well-documented specs, irradiance sensors), e.g. system 50.

## Environment and secrets lessons (2026-12-20)
- A terminal that was opened before .env was edited keeps the OLD values (environment variables beat .env). After editing .env, always open a NEW terminal.
- Never run commands that print environment values or connection strings. Check lengths or counts instead.
- .env.example must contain placeholders only. A real connection string was committed there once (commit 278cace); that Atlas password has since been changed.
- If port 8123 shows old endpoints, an old server process is still running. Check with Get-NetTCPConnection.

## Open security items (2026-12-21)
- No login rate limiting yet: an attacker can try passwords without a limit. Must be added before any public launch.
- No email verification and no password reset yet.
- Two browser tabs sending the same refresh token at the same time can log the user out (reuse detection). Frontend must serialize refresh calls.
- HTTPS, secure cookies in production and a real JWT_SECRET_KEY must be set at deployment (settings refuse the defaults outside development).

## Resolved (2026-12-25)
- Login rate limiting: done (see docs/AUTHENTICATION_DESIGN.md). Remember TRUSTED_PROXY_COUNT when deploying behind Nginx.
