import pytest

from database import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    db.seed_db()

    from app import app

    app.config["TESTING"] = True
    return app.test_client()


def login(client, email="demo@spendly.com", password="demo123"):
    return client.post("/login", data={"email": email, "password": password})


def test_get_login(client):
    assert client.get("/login").status_code == 200


def test_demo_login(client):
    resp = login(client)
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/profile")
    with client.session_transaction() as sess:
        assert sess["user_id"] == db.get_user_by_email("demo@spendly.com")["id"]


def test_registered_user_can_login(client):
    client.post(
        "/register",
        data={"name": "Asha", "email": "asha@example.com", "password": "secret123"},
    )
    resp = login(client, "asha@example.com", "secret123")
    assert resp.status_code == 302


@pytest.mark.parametrize(
    "email,password",
    [("demo@spendly.com", "wrong-password"), ("nobody@example.com", "demo123")],
)
def test_bad_credentials(client, email, password):
    resp = login(client, email, password)
    assert resp.status_code == 200
    assert b"Invalid email or password." in resp.data
    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_email_case_and_whitespace(client):
    assert login(client, "  DEMO@Spendly.com ").status_code == 302


def test_failed_login_keeps_email_not_password(client):
    resp = login(client, "demo@spendly.com", "wrong-password")
    assert b'value="demo@spendly.com"' in resp.data
    assert b"wrong-password" not in resp.data


def test_navbar_signed_out_and_in(client):
    out = client.get("/").data
    assert b"Sign in" in out and b"Sign out" not in out
    login(client)
    inn = client.get("/").data
    assert b"Demo User" in inn and b"Sign out" in inn
    assert b"Get started" not in inn


def test_logout_clears_session(client):
    login(client)
    resp = client.post("/logout")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")
    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_logout_rejects_get(client):
    assert client.get("/logout").status_code == 405


def test_login_page_redirects_when_signed_in(client):
    login(client)
    resp = client.get("/login")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/profile")
