# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

"Spendly" — a Flask expense tracker built as a step-by-step teaching project. Much of the code is intentionally stubbed; placeholder routes and files are labelled with the "Step N" in which they are meant to be implemented.

## Commands

Windows/PowerShell. The `python` command resolves to the Microsoft Store shortcut, so use the `py` launcher or the venv interpreter directly:

```powershell
py -m venv venv                                      # create venv (already present, git-ignored)
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py                     # dev server, debug mode, http://localhost:5001
.\venv\Scripts\python.exe -m pytest                  # all tests (pytest + pytest-flask)
.\venv\Scripts\python.exe -m pytest path/to/test_file.py::test_name   # single test
```

There are no tests or lint configuration yet.

## Architecture

- `app.py` — single Flask app and all routes. Implemented: `/` (landing), `/register`, `/login` (render templates only; no form handling yet). Stubbed placeholders returning plain strings: `/logout`, `/profile`, `/expenses/add`, `/expenses/<int:id>/edit`, `/expenses/<int:id>/delete`. Replace the stubs in place rather than adding duplicate routes.
- `database/db.py` — currently only a comment spec: `get_db()` (SQLite connection with `row_factory` and foreign keys enabled), `init_db()` (`CREATE TABLE IF NOT EXISTS`), `seed_db()` (sample data). The SQLite file is `expense_tracker.db`, which is git-ignored.
- `templates/` — Jinja templates extending `base.html` (blocks: `title`, `head`, `content`, `scripts`). The navbar in `base.html` is static (always shows "Sign in" / "Get started"), so it needs session-aware logic once auth exists. Links use `url_for(<endpoint>)`, so endpoint names are the function names in `app.py` (e.g. `landing`, `login`, `register`).
- `static/css/style.css`, `static/js/main.js` — shared assets loaded by `base.html`.

Currency/branding is rupee-oriented ("Track every rupee").
