import sqlite3

import pytest
from werkzeug.security import check_password_hash

from database import db


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    db.seed_db()

    from app import app

    app.config["TESTING"] = True
    return app.test_client()


def user_count():
    conn = db.get_db()
    try:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()


def post(client, name="Asha", email="asha@example.com", password="secret123"):
    return client.post(
        "/register", data={"name": name, "email": email, "password": password}
    )


def test_get_register(client):
    assert client.get("/register").status_code == 200


def test_valid_registration(client):
    before = user_count()
    resp = post(client)
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/profile")
    assert user_count() == before + 1
    row = db.get_user_by_email("asha@example.com")
    assert row["password_hash"] != "secret123"
    assert check_password_hash(row["password_hash"], "secret123")


def test_duplicate_email(client):
    before = user_count()
    resp = post(client, email="demo@spendly.com")
    assert resp.status_code == 200
    assert b"already exists" in resp.data
    assert user_count() == before


def test_duplicate_email_case_and_whitespace(client):
    before = user_count()
    resp = post(client, email="  DEMO@Spendly.com ")
    assert resp.status_code == 200
    assert b"already exists" in resp.data
    assert user_count() == before


def test_short_password(client):
    before = user_count()
    resp = post(client, password="short")
    assert resp.status_code == 200
    assert b"at least 8" in resp.data
    assert user_count() == before


@pytest.mark.parametrize("name,email", [("", "a@b.com"), ("Asha", ""), ("  ", "a@b.com")])
def test_blank_fields(client, name, email):
    before = user_count()
    resp = post(client, name=name, email=email)
    assert resp.status_code == 200
    assert b"required" in resp.data
    assert user_count() == before


def test_invalid_email(client):
    before = user_count()
    resp = post(client, email="not-an-email")
    assert resp.status_code == 200
    assert user_count() == before


def test_form_values_kept_but_not_password(client):
    resp = post(client, name="Asha", email="asha@example.com", password="short")
    assert b'value="Asha"' in resp.data
    assert b'value="asha@example.com"' in resp.data
    assert b"short" not in resp.data.replace(b"Password must be", b"")


def test_registration_signs_user_in_and_lands_on_home(client):
    resp = post(client)
    assert resp.status_code == 302
    page = client.get(resp.headers["Location"])
    assert page.status_code == 200
    assert b"Asha" in page.data and b"Sign out" in page.data
