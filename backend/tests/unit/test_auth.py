import jwt

from app.config.settings import get_settings

USER = {"email": "Alice@Example.com", "password": "correct-horse-battery", "full_name": "Alice"}


def register(client, **over):
    return client.post("/api/v1/auth/register", json={**USER, **over})


def login(client, email="alice@example.com", password=USER["password"]):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_register_ok_and_no_password_in_response(client):
    r = register(client)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "alice@example.com"          # normalised to lower case
    assert body["role"] == "user"
    assert "password" not in r.text and "hash" not in r.text


def test_password_is_stored_as_argon2id_hash(client, db):
    register(client)
    stored = db["users"].docs[0]["password_hash"]
    assert stored.startswith("$argon2id$")
    assert USER["password"] not in stored


def test_duplicate_email_rejected_case_insensitive(client):
    assert register(client).status_code == 201
    assert register(client, email="ALICE@example.com").status_code == 409


def test_short_password_rejected(client):
    assert register(client, password="short").status_code == 422


def test_login_and_me(client):
    register(client)
    r = login(client)
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "alice@example.com"


def test_wrong_password_and_unknown_email_look_the_same(client):
    register(client)
    a = login(client, password="wrong-password-123")
    b = login(client, email="nobody@example.com")
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_me_requires_valid_token(client):
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.get("/api/v1/users/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_token_signed_with_other_key_rejected(client):
    register(client)
    good = login(client).json()["access_token"]
    payload = jwt.decode(good, options={"verify_signature": False})
    forged = jwt.encode(payload, "another-secret-key-another-secret-key", algorithm="HS256")
    assert client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_expired_token_rejected(client):
    register(client)
    good = login(client).json()["access_token"]
    payload = jwt.decode(good, options={"verify_signature": False})
    s = get_settings()
    payload["exp"] = 1
    expired = jwt.encode(payload, s.jwt_secret_key, algorithm=s.jwt_algorithm)
    assert client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
