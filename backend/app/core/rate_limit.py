"""
Brute-force protection for login (and spam protection for registration), stored in MongoDB so it survives restarts
and works with several server processes.

Login is limited three ways, because each way alone has a hole:
  * per IP address          - stops one machine trying many accounts
  * per email + IP address  - stops one machine hammering one account
  * per email (any IP)      - stops a spread-out attack on one account (higher limit, so a stranger cannot easily lock you out)
The limit is checked BEFORE the password, so a correct password does not get through while blocked.
"""
import hashlib
from datetime import datetime, timedelta, timezone

from app.database.repositories.rate_limits import RateLimitRepository

LOGIN_WINDOW = timedelta(minutes=15)
LOGIN_LIMITS = {"ip": 30, "pair": 5, "email": 20}          # failed attempts allowed inside the window
REGISTER_WINDOW = timedelta(hours=1)
REGISTER_LIMIT = 10                                        # registration tries per IP per window


def _digest(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()[:24]     # emails are not stored in clear text here


def _login_keys(ip: str, email: str) -> dict[str, str]:
    e = _digest(email)
    return {"ip": f"login:ip:{ip}", "pair": f"login:pair:{e}:{ip}", "email": f"login:email:{e}"}


async def login_blocked(repo: RateLimitRepository, ip: str, email: str) -> int | None:
    """Seconds to wait if this attempt must be refused, otherwise None."""
    since = datetime.now(timezone.utc) - LOGIN_WINDOW
    for name, key in _login_keys(ip, email).items():
        if await repo.count_since(key, since) >= LOGIN_LIMITS[name]:
            return int(LOGIN_WINDOW.total_seconds())
    return None


async def record_login_failure(repo: RateLimitRepository, ip: str, email: str) -> None:
    await repo.add(list(_login_keys(ip, email).values()), datetime.now(timezone.utc), LOGIN_WINDOW)


async def clear_login_failures(repo: RateLimitRepository, ip: str, email: str) -> None:
    await repo.clear(_login_keys(ip, email)["pair"])            # a good login forgives this person on this machine only


async def register_blocked_and_record(repo: RateLimitRepository, ip: str) -> int | None:
    key = f"register:ip:{ip}"
    now = datetime.now(timezone.utc)
    if await repo.count_since(key, now - REGISTER_WINDOW) >= REGISTER_LIMIT:
        return int(REGISTER_WINDOW.total_seconds())
    await repo.add([key], now, REGISTER_WINDOW)
    return None
