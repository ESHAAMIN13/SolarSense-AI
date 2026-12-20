from datetime import datetime, timedelta, timezone

PW = "a-long-test-password"
COOKIE = "refresh_token"


def register_login(client, email="alice@example.com"):
    client.post("/api/v1/auth/register", json={"email": email, "password": PW})
    r = client.post("/api/v1/auth/login", json={"email": email, "password": PW})
    return r


def set_cookie(client, value):
    client.cookies.clear()
    if value is not None:
        client.cookies.set(COOKIE, value, path="/api/v1/auth")


def refresh_with(client, value):
    set_cookie(client, value)
    return client.post("/api/v1/auth/refresh")


def raw_from(response):
    return response.cookies.get(COOKIE)


def test_login_sets_safe_cookie(client):
    r = register_login(client)
    header = r.headers["set-cookie"].lower()
    assert COOKIE in header and "httponly" in header and "samesite=strict" in header
    assert "path=/api/v1/auth" in header
    assert "secure" not in header                       # development over http; production sets Secure
    assert r.json()["access_token"]


def test_refresh_gives_new_access_token_and_new_cookie(client):
    first = raw_from(register_login(client))
    r = refresh_with(client, first)
    assert r.status_code == 200
    new_cookie = raw_from(r)
    assert new_cookie and new_cookie != first
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == "alice@example.com"


def test_refresh_token_is_stored_only_as_hash(client, db):
    raw = raw_from(register_login(client))
    docs = db["refresh_tokens"].docs
    assert len(docs) == 1
    assert raw not in str(docs) and len(docs[0]["token_hash"]) == 64


def test_reused_token_is_rejected_and_kills_the_whole_chain(client):
    t1 = raw_from(register_login(client))
    t2 = raw_from(refresh_with(client, t1))            # t1 is now used up
    assert refresh_with(client, t1).status_code == 401  # someone replays t1 (thief or bug)
    assert refresh_with(client, t2).status_code == 401  # so t2, the newest token, is revoked too


def test_refresh_without_or_with_garbage_cookie(client):
    assert refresh_with(client, None).status_code == 401
    assert refresh_with(client, "garbage").status_code == 401


def test_failed_refresh_clears_cookie(client):
    r = refresh_with(client, "garbage")
    assert r.status_code == 401
    assert COOKIE in r.headers["set-cookie"] and ("max-age=0" in r.headers["set-cookie"].lower()
                                                  or "1970" in r.headers["set-cookie"])


def test_logout_revokes_and_clears_cookie(client):
    t1 = raw_from(register_login(client))
    set_cookie(client, t1)
    r = client.post("/api/v1/auth/logout")
    assert r.status_code == 204
    assert COOKIE in r.headers["set-cookie"]
    assert refresh_with(client, t1).status_code == 401


def test_logout_without_cookie_is_fine(client):
    client.cookies.clear()
    assert client.post("/api/v1/auth/logout").status_code == 204


def test_expired_refresh_token_rejected(client, db):
    t1 = raw_from(register_login(client))
    db["refresh_tokens"].docs[0]["expires_at"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    assert refresh_with(client, t1).status_code == 401


def test_logout_of_one_user_does_not_affect_another(client):
    a = raw_from(register_login(client, "alice@example.com"))
    b = raw_from(register_login(client, "bob@example.com"))
    set_cookie(client, a)
    client.post("/api/v1/auth/logout")
    assert refresh_with(client, b).status_code == 200


def test_deactivated_user_cannot_refresh(client, db):
    t1 = raw_from(register_login(client))
    db["users"].docs[0]["is_active"] = False
    assert refresh_with(client, t1).status_code == 401
