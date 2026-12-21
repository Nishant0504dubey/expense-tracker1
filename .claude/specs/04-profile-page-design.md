# Spec: Profile Page Design

## Overview

Replace the `/profile` placeholder string with a real, designed profile page for the signed-in user. The page shows who the user is (name, email, member-since), a summary of their spending (total spent, number of expenses, top category), a per-category breakdown, and a list of recent expenses, all in rupees. It sits right after authentication (Step 3) because it is the first page a user lands on after signing in, and it gives the later expense CRUD steps (7-9) a place to link back to. This step is read-only: no editing of profile data and no expense creation.

## Depends on

- Step 1 — Database setup (`users` and `expenses` tables, `get_db()`, `seed_db()`)
- Step 2 — Registration (`create_user`, `get_user_by_email`)
- Step 3 — Login and Logout (`session["user_id"]`, session-aware navbar)

## Routes

- `GET /profile` — render the profile page for the signed-in user; redirect to `/login` if not signed in — logged-in (existing placeholder route, replaced in place)

No other new routes. Do not add a duplicate `/profile` route.

## Database changes

No database changes. The existing `users` (`id`, `name`, `email`, `password_hash`, `created_at`) and `expenses` (`id`, `user_id`, `amount`, `category`, `date`, `description`, `created_at`) tables in `database/db.py` hold everything the page needs.

New read-only helper functions go in `database/db.py` (functions, not schema):

- `get_user_by_id(user_id)` — return the user row or None
- `get_expense_summary(user_id)` — return total amount, expense count, and the top category
- `get_category_totals(user_id)` — return rows of (category, total), highest first
- `get_recent_expenses(user_id, limit=10)` — return the newest expenses by `date` desc, then `id` desc

## Templates

**Create:**
- `templates/profile.html` — extends `base.html`; sections: profile header (avatar initial, name, email, member since), summary stat cards, category breakdown, recent expenses list, empty state

**Modify:**
- `templates/base.html` — make the navbar user name (`.nav-user`) a link to `url_for('profile')`

## Files to change

- `app.py` — replace the `profile` placeholder; import the new db helpers
- `database/db.py` — add the four helper functions above
- `templates/base.html` — link the navbar user name to the profile
- `static/css/style.css` — add profile page styles (new section at the end)

## Files to create

- `templates/profile.html`
- `tests/test_profile.py` — pytest tests for the profile route and the db helpers

## New dependencies

No new dependencies.

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; never select or render `password_hash` on this page
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Reuse existing variables (`--paper-card`, `--border`, `--accent`, `--accent-light`, `--font-display`, `--radius-md`, etc.); add new variables to `:root` rather than inline values if something is missing
- Query by `session["user_id"]` only; never accept a user id from the URL or form, so one user cannot view another's data
- If the session user no longer exists in the DB, clear the session and redirect to `/login`
- Show amounts in rupees with the `₹` symbol, two decimals, and thousands separators
- Aggregate in SQL (`SUM`, `COUNT`, `GROUP BY`), not in Python loops over all rows
- Jinja autoescaping stays on; do not use `|safe` on user-provided text (expense descriptions)
- Layout must be responsive: stat cards and the two-column section stack into one column on narrow screens
- Show a friendly empty state with a prompt to add an expense (link to `url_for('add_expense')`) when the user has no expenses; totals show `₹0.00`
- Keep this step read-only: no forms, no profile editing, no expense mutation

## Definition of done

- [ ] Visiting `/profile` while signed out redirects to `/login`
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on a styled profile page, not the old placeholder text
- [ ] The header shows the user's name, email, and a "Member since" date
- [ ] Summary cards show total spent, number of expenses, and top category; for the seeded demo user these match the 8 seeded expenses (total ₹6,839.25, 8 expenses, top category Shopping)
- [ ] The category breakdown lists each category with its total, ordered highest first
- [ ] The recent expenses list shows the newest expenses first, with date, description, category and amount
- [ ] A newly registered user with no expenses sees `₹0.00`, a zero count, and the empty state with an add-expense link
- [ ] Clicking the user name in the navbar opens `/profile`
- [ ] A second user never sees the first user's expenses
- [ ] The page uses only CSS variables (no hex values in the new CSS) and renders correctly at mobile width (~375px) and desktop width
- [ ] An expense description containing `<script>` renders as literal text

