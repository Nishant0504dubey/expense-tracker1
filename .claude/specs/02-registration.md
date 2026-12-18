# Spec: Registration

## Overview

Implement user registration so a visitor can create a Spendly account. The `/register` route currently only renders `register.html`; this step adds POST handling that validates the form, hashes the password, inserts a row into `users`, and redirects to the login page. It is the first piece of authentication and unblocks login/logout (Step 3).

## Depends on

- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`).

## Routes

- `GET /register` — render the registration form — public (existing route, unchanged behaviour)
- `POST /register` — validate input, create the user, redirect to `/login` on success; re-render the form with an error on failure — public

(Same `register` view function; extend it with `methods=["GET", "POST"]`. Do not add a duplicate route.)

## Database changes

No database changes. The existing `users` table (`id`, `name`, `email` UNIQUE, `password_hash`, `created_at`) in `database/db.py` is sufficient.

## Templates

**Create:** none

**Modify:**
- `templates/register.html` — change form `action` to `{{ url_for('register') }}`; keep entered `name` and `email` values on re-render (`value="{{ name or '' }}"`); keep the existing `error` block; optionally add a confirm-password field.

## Files to change

- `app.py` — extend `register` to handle POST (validation, insert, redirect); import `request`, `redirect`, `url_for`, `flash` as needed.
- `templates/register.html` — as above.
- `database/db.py` — optionally add a small helper such as `create_user(name, email, password)` / `get_user_by_email(email)`.

## Files to create

- `tests/test_registration.py` — pytest tests for the registration flow.

## New dependencies

No new dependencies.

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only (`?` placeholders, never f-strings in SQL)
- Passwords hashed with werkzeug (`generate_password_hash`); never store or log plaintext
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Normalise email: strip whitespace and lowercase before checking/storing
- Validation: name and email required and non-blank; email must contain `@`; password at least 8 characters (matches the form placeholder)
- Duplicate email: catch `sqlite3.IntegrityError` (or check first) and show "An account with that email already exists" — do not crash
- Always close the DB connection (`try/finally`)
- Replace the existing `register` stub in place; do not add a duplicate route

## Definition of done

- [ ] `GET /register` renders the form with no errors
- [ ] Submitting valid name, email and password (8+ chars) redirects to `/login`
- [ ] A new row appears in `users`, and `password_hash` is a werkzeug hash, not the plaintext password
- [ ] Submitting an email that already exists (e.g. `demo@spendly.com`) re-renders the form with a clear error and creates no new row
- [ ] An email differing only in case or surrounding whitespace is treated as the same email
- [ ] A password shorter than 8 characters shows an error and creates no user
- [ ] Empty name or email shows an error and creates no user
- [ ] After a failed submit, the name and email fields stay filled in; the password field is empty
- [ ] `pytest tests/test_registration.py` passes
