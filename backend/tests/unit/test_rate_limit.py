from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from app.core import network, rate_limit

PW = "a-long-test-password"
EMAIL = "alice@example.com"


def register(client, email=EMAIL):
    return client.post("/api/v1/auth/register", json={"email": email, "password": PW})


def login(client, email=EMAIL, password=PW, headers=None):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password}, headers=headers or {})


def wrong(client, email=EMAIL, headers=None):
    return login(client, email, "wrong-password-123", headers)


def trust_proxies(monkeypatch, count):
    monkeypatch.setattr("app.core.network.get_settings", lambda: SimpleNamespace(trusted_proxy_count=count))


# ---------- login: per email + IP ----------
def test_blocks_after_five_failures_even_for_the_correct_password(client):
    register(client)
    assert [wrong(client).status_code for _ in range(5)] == [401] * 5
    sixth = wrong(client)
    assert sixth.status_code == 429 and sixth.headers["retry-after"] == "900"
    assert "later" in sixth.json()["detail"]
    assert login(client).status_code == 429               # the right password does not get through while blocked


def test_unknown_and_known_email_get_the_same_answer(client):
    register(client)
    for _ in range(5):
        wrong(client, "nobody@example.com")
        wrong(client)
    ghost, real = wrong(client, "nobody@example.com"), wrong(client)
    assert ghost.status_code == real.status_code == 429 and ghost.json() == real.json()


def test_a_good_login_resets_the_counter(client):
    register(client)
    for _ in range(4):
        wrong(client)
    assert login(client).status_code == 200
    assert [wrong(client).status_code for _ in range(4)] == [401] * 4
    assert login(client).status_code == 200


def test_blocking_one_account_does_not_block_another_on_the_same_machine(client):
    register(client)
    register(client, "bob@example.com")
    for _ in range(6):
        wrong(client)
    assert login(client).status_code == 429
    assert login(client, "bob@example.com").status_code == 200


# ---------- login: per IP ----------
def test_one_machine_trying_many_accounts_is_stopped(client, monkeypatch):
    monkeypatch.setattr(rate_limit, "LOGIN_LIMITS", {"ip": 3, "pair": 5, "email": 20})
    register(client, "bob@example.com")
    for i in range(3):
        assert wrong(client, f"ghost{i}@example.com").status_code == 401
    assert login(client, "bob@example.com").status_code == 429


# ---------- login: spread-out attack on one account ----------
def test_attack_on_one_account_from_many_addresses_is_stopped(client, monkeypatch):
    trust_proxies(monkeypatch, 1)
    monkeypatch.setattr(rate_limit, "LOGIN_LIMITS", {"ip": 30, "pair": 5, "email": 3})
    register(client)
    for i in range(3):
        assert wrong(client, headers={"X-Forwarded-For": f"1.1.1.{i}"}).status_code == 401
    assert login(client, headers={"X-Forwarded-For": "2.2.2.2"}).status_code == 429


# ---------- the address cannot be faked ----------
def test_forged_forwarded_for_header_is_ignored_without_a_trusted_proxy(client):
    register(client)
    codes = [wrong(client, headers={"X-Forwarded-For": f"9.9.9.{i}"}).status_code for i in range(6)]
    assert codes == [401] * 5 + [429]


@pytest.mark.parametrize("count,expected", [(0, "10.0.0.1"), (1, "7.7.7.7"), (2, "8.8.8.8"), (3, "9.9.9.9"), (4, "10.0.0.1")])
def test_client_ip_picks_the_entry_our_own_proxy_added(monkeypatch, count, expected):
    trust_proxies(monkeypatch, count)
    request = SimpleNamespace(headers={"x-forwarded-for": "9.9.9.9, 8.8.8.8, 7.7.7.7"}, client=SimpleNamespace(host="10.0.0.1"))
    assert network.client_ip(request) == expected


# ---------- time and privacy ----------
def test_old_failures_do_not_count_and_recent_ones_do(client, db):
    register(client)
    key = rate_limit._login_keys("testclient", EMAIL)["pair"]
    now = datetime.now(timezone.utc)
    db["rate_limit_events"].docs.extend({"key": key, "at": now - timedelta(minutes=20)} for _ in range(5))
    assert login(client).status_code == 200
    db["rate_limit_events"].docs.extend({"key": key, "at": now - timedelta(minutes=1)} for _ in range(5))
    assert login(client).status_code == 429


def test_emails_are_not_stored_in_clear_text(client, db):
    register(client)
    wrong(client)
    assert db["rate_limit_events"].docs
    assert EMAIL not in str(db["rate_limit_events"].docs)


# ---------- registration ----------
def test_registration_spam_from_one_machine_is_stopped(client, monkeypatch):
    monkeypatch.setattr(rate_limit, "REGISTER_LIMIT", 3)
    assert [register(client, f"user{i}@example.com").status_code for i in range(3)] == [201] * 3
    blocked = register(client, "user3@example.com")
    assert blocked.status_code == 429 and blocked.headers["retry-after"] == "3600"
