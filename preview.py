"""Shows the frontend with made-up data: python preview.py

This is not the backend. It never saves anything: every form just comes back
with a message. The real app goes in app.py. Use this file to see what
each template expects to receive (FRONTEND.md has the full list).
"""
from calendar import month_name

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "preview-only"

THIS_MONTH = "2026-12"
DAYS_LEFT = 9  # pretend today is 22 December 2026
BUDGET = {"salary": 5_000_000, "savings": 1_000_000, "to_spend": 4_000_000}

LIMITS = [
    (1, "Groceries", 1_500_000),
    (2, "Entertainment", 800_000),
    (3, "Clothes", 600_000),
    (4, "Education and books", 500_000),
    (5, "Other", 600_000),
]
NAMES = {id: name for id, name, limit in LIMITS}

ROWS = [  # day, description, category id, amount
    (22, "Korzinka", 1, 120_000), (21, "Cinema ticket", 2, 60_000),
    (20, "Taxi to the centre", 5, 35_000), (19, "Winter jacket", 3, 450_000),
    (18, "Makro", 1, 180_000), (17, "Book, Clean Code", 4, 85_000),
    (15, "Coffee with Aziz", 2, 45_000), (14, "Korzinka", 1, 210_000),
    (12, "Scarf", 3, 200_000), (10, "Udemy course", 4, 65_000),
    (9, "Bakery", 1, 40_000), (9, "Phone top-up", 5, 50_000),
    (8, "Concert", 2, 120_000), (7, "Fruit market", 1, 85_000),
    (6, "Taxi", 5, 45_000), (5, "", 5, 30_000),
    (5, "Bowling", 2, 75_000), (4, "Korzinka", 1, 70_000),
    (3, "Haircut", 5, 45_000), (3, "Milk and eggs", 1, 55_000),
    (2, "Coffee", 2, 40_000), (1, "Korzinka", 1, 60_000),
    (1, "Metro card", 5, 35_000),
]
EXPENSES = [
    {"id": i, "date": f"2026-12-{day:02}", "description": description,
     "category_id": category_id, "category": NAMES[category_id], "amount": amount}
    for i, (day, description, category_id, amount) in enumerate(ROWS, start=1)
]


def shift(value, step):
    """shift("2026-12", 1) -> "2027-01" """
    year, month = map(int, value.split("-"))
    months = year * 12 + (month - 1) + step
    return f"{months // 12}-{months % 12 + 1:02}"


def month_info(value):
    year, month = map(int, value.split("-"))
    previous = shift(value, -1)
    return {
        "value": value, "name": month_name[month], "label": f"{month_name[month]} {year}",
        "prev": previous, "prev_name": month_name[int(previous[5:])], "next": shift(value, 1),
    }


def common():
    """The variables most pages share. Only December 2026 has data."""
    month = month_info(request.args.get("month", THIS_MONTH))
    has_data = month["value"] == THIS_MONTH
    rows = EXPENSES if has_data else []
    categories = [
        {"id": id, "name": name, "limit": limit if has_data else 0,
         "spent": sum(e["amount"] for e in rows if e["category_id"] == id)}
        for id, name, limit in LIMITS
    ]
    spent = sum(e["amount"] for e in rows)
    return {
        "month": month, "categories": categories, "spent": spent,
        "budget": BUDGET if has_data else None,
        "left": BUDGET["to_spend"] - spent if has_data else None,
        "days_left": DAYS_LEFT if has_data else None,
    }, rows


def not_saved(endpoint, **values):
    flash("This is only a preview, so nothing was saved.")
    return redirect(url_for(endpoint, **values))


@app.route("/")
def home():
    data, rows = common()
    past = [2_200_000, 2_900_000, 2_500_000, 3_200_000, 2_600_000]  # the five months before
    months = [
        {"label": month_info(shift(data["month"]["value"], step))["name"][:3], "total": total}
        for step, total in zip(range(-5, 1), past + [data["spent"]])
    ]
    return render_template(
        "index.html", **data, recent=rows[:4], months=months, total_saved=8_400_000,
        average=sum(past) // len(past),
        safe_today=(data["left"] or 0) // DAYS_LEFT // 1000 * 1000,
    )


@app.route("/expenses")
def expenses():
    data, rows = common()
    category = request.args.get("category", type=int)
    show = request.args.get("show", default=10, type=int)
    if category:
        rows = [e for e in rows if e["category_id"] == category]
    return render_template(
        "expenses.html", **data, expenses=rows[:show], count=len(rows),
        total=sum(e["amount"] for e in rows), selected_category=category,
    )


@app.route("/add", methods=["GET", "POST"])
def add_expense():
    data, _ = common()
    if request.method == "POST":
        if not request.form["amount"].strip():  # one example of showing an error
            errors = {"amount": "Enter an amount greater than zero."}
            return render_template("expense_form.html", **data, expense=request.form, errors=errors)
        another = request.form.get("next") == "another"
        return not_saved("add_expense" if another else "expenses")
    day = "22" if data["budget"] else "01"
    return render_template("expense_form.html", **data, expense={"date": f"{data['month']['value']}-{day}"})


@app.route("/expenses/<int:id>/edit", methods=["GET", "POST"])
def edit_expense(id):
    if request.method == "POST":
        return not_saved("expenses")
    data, _ = common()
    expense = EXPENSES[id - 1]
    # Count what is left as if this expense was not there yet
    data["left"] += expense["amount"]
    for c in data["categories"]:
        if c["id"] == expense["category_id"]:
            c["spent"] -= expense["amount"]
    return render_template("expense_form.html", **data, expense=expense)


@app.route("/expenses/<int:id>/delete", methods=["POST"])
def delete_expense(id):
    return not_saved("expenses")


@app.route("/budget", methods=["GET", "POST"])
def budget():
    data, _ = common()
    if request.method == "POST":
        return not_saved("home", month=data["month"]["value"])
    if request.args.get("copy_from") == THIS_MONTH:
        data["budget"] = BUDGET
        for c, (_, _, limit) in zip(data["categories"], LIMITS):
            c["limit"] = limit
    return render_template("budget.html", **data)


if __name__ == "__main__":
    app.run(debug=True)
