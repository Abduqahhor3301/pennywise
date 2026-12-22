# Pennywise frontend

See it with made-up data: `python preview.py`, then open http://127.0.0.1:5000.

## Files

| File | What it is |
| --- | --- |
| `templates/base.html` | Header, menu and flash messages. Every page extends it. |
| `templates/_macros.html` | Reusable pieces: money, dates, bars, icons |
| `templates/index.html` | Home |
| `templates/expenses.html` | List of expenses |
| `templates/expense_form.html` | Add and edit |
| `templates/budget.html` | Monthly budget |
| `static/css/style.css` | All styles. Colours are at the top, phone layout at the bottom. |
| `static/js/app.js` | Live totals, spaces in amounts, phone menu, delete question |

## Routes the templates link to

The function names matter because the templates call `url_for("home")` and so on.
Every page links to `home`, `expenses` and `budget`, so a missing one gives a `BuildError`.
Start `app.py` with all six, even if some only return `"todo"`.

| Function | URL | Methods | Reads |
| --- | --- | --- | --- |
| `home` | `/` | GET | `?month=2026-12` |
| `expenses` | `/expenses` | GET | `?month=`, `?category=2`, `?show=20` |
| `add_expense` | `/add` | GET, POST | `?month=` |
| `edit_expense(id)` | `/expenses/<int:id>/edit` | GET, POST | |
| `delete_expense(id)` | `/expenses/<int:id>/delete` | POST | |
| `budget` | `/budget` | GET, POST | `?month=`, `?copy_from=2026-11` |

## Variables each template needs

All money is a whole number (`int`). All dates are text like `"2026-12-22"`.

**Every page:** `month`, a dictionary:
`{"value": "2026-12", "name": "December", "label": "December 2026", "prev": "2026-11", "prev_name": "November", "next": "2027-01"}`

**`categories`** (every page): a list of `{"id", "name", "limit", "spent"}`

**An expense:** `{"id", "date", "description", "category_id", "category", "amount"}`, where `category` is the name

| Template | Also needs |
| --- | --- |
| `index.html` | `budget`, `spent`, `left`, `days_left`, `safe_today`, `total_saved`, `average`, `months` (oldest first, `{"label", "total"}`), `recent` (expenses) |
| `expenses.html` | `expenses`, `count` and `total` (for all matches, not only the ones shown), `selected_category` (`int` or `None`) |
| `expense_form.html` | `expense`, `left`, `days_left`, optional `errors` |
| `budget.html` | `budget`, optional `errors` |

- `budget` is `{"salary", "savings", "to_spend"}`, or `None` when the month has none. Then `left` is `None` too.
- `days_left` is `None` for any month that is not the current one.
- `safe_today` is `left` divided by `days_left`, rounded down to 1 000 and never below 0. On the last day `days_left` is 0, so divide by at least 1.
- When adding, `expense` only needs `date`. When editing, leave this expense out of `left` and `spent`, otherwise it is counted twice.
- `errors` looks like `{"amount": "Enter an amount greater than zero."}`. Pass `request.form` back as `expense` to keep what was typed.

## What the forms send

Amounts arrive with spaces, as `"1 500 000"`. Remove the spaces before `int()`.
Check everything again in Python: the browser checks are easy to skip.

| Form | Fields |
| --- | --- |
| Expense | `amount`, `category_id`, `date`, `description`, and `next="another"` from the second button |
| Budget | `salary`, `savings`, one `limit_<id>` per category, and `new_name` / `new_limit` for added categories (`request.form.getlist`) |

The forms already include a CSRF token as soon as you turn on `CSRFProtect` from Flask-WTF.
