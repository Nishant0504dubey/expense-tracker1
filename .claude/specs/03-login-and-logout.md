# Spec: Login and Logout

## Overview

Let a registered user sign in and out. `/login` currently only renders `login.html`, and `/logout` is a placeholder string. This step adds credential checking against the `users` table, a Flask session that records who is signed in, and a logout that clears it. The navbar in `base.html` is static, so it also becomes session-aware. This completes the authentication foundation that the profile (Step 4) and expense routes (Steps 7-9) will rely on.

## Depends on

- Step 1 — Database setup (`users` table, `get_db()`)
- Step 2 — Registration (`create_user`, `get_user_by_email`, redirect to `/login` after signup)

## Routes

- `GET /login` — render the sign-in form; if already signed in, redirect to `/profile` — public (existing route, extended)
- `POST /login` — validate credentials, start the session, redirect to `/profile`; re-render the form with an error on failure — public
- `POST /logout` — clear the session and redirect to `/` — logged-in (a signed-out request just redirects to `/`)

Extend the existing `login` and `logout` view functions in place. Do not add duplicate routes. `/profile` is still the Step 4 placeholder, so the redirect target will show its placeholder text for now.

## Database changes

No database changes. `database/db.py` already has `get_user_by_email(email)`, which returns a `sqlite3.Row` with `password_hash`. Verify with werkzeug's `check_password_hash` in the route, so no new helper is required.

## Templates

**Create:** none

**Modify:**
- `templates/login.html` — form `action` becomes `{{ url_for('login') }}`; keep the entered email on a failed login (`value="{{ email or '' }}"`); keep the existing `.auth-error` block. Never echo the password.
- `templates/base.html` — navbar uses `session.user_id`. Signed out: show "Sign in" and "Get started" as now. Signed in: show the user's name and a "Sign out" button inside a `<form method="POST" action="{{ url_for('logout') }}">`.

## Files to change

- `app.py` — set `app.secret_key`; implement `login` (GET and POST) and `logout`; add a context processor that exposes the current user's name to templates; import `session`, `check_password_hash`.
- `templates/login.html` — as above.
- `templates/base.html` — as above.
- `static/css/style.css` — only if the navbar sign-out button needs styling, using existing CSS variables.

## Files to create

- `tests/test_auth.py` — pytest tests for login and logout.

## New dependencies

No new dependencies. Flask sessions and werkzeug are already installed.

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; verify with `check_password_hash`, never compare plaintext
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Secret key: read from the `SECRET_KEY` environment variable, with a clearly marked development-only fallback. Never commit a real secret.
- Normalise email (strip, lowercase) the same way registration does, so lookup matches the stored value
- Use one generic error for both unknown email and wrong password ("Invalid email or password.") so accounts can't be enumerated
- Store only `user_id` (and optionally `user_name`) in the session, never the password hash
- Logout must be POST-only, so a link or image can't sign the user out
- On login success, call `session.clear()` before setting `user_id`
- Do not redirect to a user-supplied `next` URL (avoids open redirects)
- Replace the existing `login` and `logout` stubs in place

## Definition of done

- [ ] `GET /login` renders the form with no error
- [ ] Logging in as `demo@spendly.com` / `demo123` redirects to `/profile`
- [ ] A user created through `/register` can then sign in with those credentials
- [ ] A wrong password shows "Invalid email or password." and does not sign the user in
- [ ] An unknown email shows the same message
- [ ] Email case and surrounding whitespace do not matter at login
- [ ] After a failed login the email field stays filled and the password field is empty
- [ ] While signed in, the navbar shows the user's name and a "Sign out" button instead of "Sign in" / "Get started"
- [ ] Clicking "Sign out" returns to `/` and the navbar shows "Sign in" / "Get started" again
- [ ] `GET /logout` is rejected with 405
- [ ] Visiting `/login` while signed in redirects to `/profile`
- [ ] `pytest tests/test_auth.py` passes
