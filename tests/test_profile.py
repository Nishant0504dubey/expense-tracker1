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


def demo_id():
    return db.get_user_by_email("demo@spendly.com")["id"]


def test_profile_requires_login(client):
    resp = client.get("/profile")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/login")


def test_demo_profile_contents(client):
    login(client)
    resp = client.get("/profile")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Demo User" in html
    assert "demo@spendly.com" in html
    assert "\u20b96,839.25" in html
    assert "Shopping" in html
    assert "password" not in html.lower()


def test_new_user_sees_empty_state(client):
    client.post(
        "/register",
        data={"name": "Asha", "email": "asha@example.com", "password": "secret123"},
    )
    html = client.get("/profile").get_data(as_text=True)
    assert "\u20b90.00" in html
    assert "/expenses/add" in html
    assert "Groceries" not in html
    assert "Electricity bill" not in html


def test_stale_session_redirects_and_clears(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 9999
    resp = client.get("/profile")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/login")
    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_description_is_escaped(client):
    conn = db.get_db()
    conn.execute(
        "INSERT INTO expenses (user_id, amount, category, date, description) "
        "VALUES (?, 1, 'Other', '2099-01-01', '<script>alert(1)</script>')",
        (demo_id(),),
    )
    conn.commit()
    conn.close()
    login(client)
    html = client.get("/profile").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_summary_helper(client):
    s = db.get_expense_summary(demo_id())
    assert s["count"] == 8
    assert s["total"] == pytest.approx(6839.25)
    assert s["top_category"] == "Shopping"


def test_summary_helper_empty(client):
    uid = db.create_user("Eve", "eve@example.com", "secret123")
    s = db.get_expense_summary(uid)
    assert s == {"total": 0, "count": 0, "top_category": None}


def test_category_totals_ordered(client):
    totals = [r["total"] for r in db.get_category_totals(demo_id())]
    assert totals == sorted(totals, reverse=True)


def test_recent_expenses_order_and_limit(client):
    rows = db.get_recent_expenses(demo_id(), limit=3)
    assert len(rows) == 3
    dates = [r["date"] for r in rows]
    assert dates == sorted(dates, reverse=True)


def test_get_user_by_id_has_no_password_hash(client):
    row = db.get_user_by_id(demo_id())
    assert row["email"] == "demo@spendly.com"
    assert "password_hash" not in row.keys()
