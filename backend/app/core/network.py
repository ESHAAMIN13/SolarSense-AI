from fastapi import Request

from app.config.settings import get_settings


def client_ip(request: Request) -> str:
    """
    The caller's IP address. X-Forwarded-For can be forged by anyone, so it is only used when the app really runs behind
    TRUSTED_PROXY_COUNT proxies, and then only the entry that our own proxy added (counted from the right) is trusted.
    """
    count = get_settings().trusted_proxy_count
    if count > 0:
        parts = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        if len(parts) >= count:
            return parts[-count]
    return request.client.host if request.client else "unknown"
