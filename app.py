import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import apology, login_required, VND
from datetime import datetime

# Configure application
app = Flask(__name__)
# Custom filter
app.jinja_env.filters["VND"] = VND

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")

# Reuse from Problem Set 9
@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    # Get curren date
    date = datetime.now().date()
    date = str(date)
    date = date.rstrip().split("-")

    month = int(date[1])
    year = int(date[0])

    # Get total income, expenses, and savings in current month
    total_income = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
    total_expenses = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
    total_savings = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)

    # Calculate remaining money in current month
    if total_income[0]["TOTAL"] and total_expenses[0]["TOTAL"] and total_savings[0]["TOTAL"]:
        remaining_money = total_income[0]["TOTAL"] - total_expenses[0]["TOTAL"] - total_savings[0]["TOTAL"]
    elif total_income[0]["TOTAL"] and total_expenses[0]["TOTAL"]:
        remaining_money = total_income[0]["TOTAL"] - total_expenses[0]["TOTAL"]
    elif total_income[0]["TOTAL"] and total_savings[0]["TOTAL"]:
        remaining_money = total_income[0]["TOTAL"] - total_savings[0]["TOTAL"]
    elif total_income[0]["TOTAL"]:
        remaining_money = total_income[0]["TOTAL"]
    elif total_expenses[0]["TOTAL"]:
        remaining_money = -total_expenses[0]["TOTAL"]
    else:
        remaining_money = 0

    # Make sure remaing money exist for each user
    users_id = db.execute("SELECT user_id FROM remaining_money")
    flag = 0
    for user_id in users_id:
        if session["user_id"] == user_id["user_id"]:
            flag = 1
    if flag == 0:
        db.execute("INSERT INTO remaining_money VALUES (?, ?)", session["user_id"], 0)

    funds = db.execute("SELECT * FROM funds WHERE user_id = ?", session["user_id"])

    return render_template("index.html", month=month, year=year, total_income=total_income[0]["TOTAL"], total_expenses=total_expenses[0]["TOTAL"], total_savings=total_savings[0]["TOTAL"], remaining_money=remaining_money, funds=funds)

@app.route("/dashboard", methods=["POST"])
@login_required
def dashboard():
    # Get month that user input
    month = request.form.get("month")
    year = request.form.get("year")
    if month and year:
        month = int(month)
        year = int(year)
        total_income = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        total_expenses = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        total_savings = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        # Calculate remaining money in this month
        if total_income[0]["TOTAL"] and total_expenses[0]["TOTAL"] and total_savings[0]["TOTAL"]:
            remaining_money = total_income[0]["TOTAL"] - total_expenses[0]["TOTAL"] - total_savings[0]["TOTAL"]
        elif total_income[0]["TOTAL"] and total_expenses[0]["TOTAL"]:
            remaining_money = total_income[0]["TOTAL"] - total_expenses[0]["TOTAL"]
        elif total_income[0]["TOTAL"] and total_savings[0]["TOTAL"]:
            remaining_money = total_income[0]["TOTAL"] - total_savings[0]["TOTAL"]
        elif total_income[0]["TOTAL"]:
            remaining_money = total_income[0]["TOTAL"]
        elif total_expenses[0]["TOTAL"]:
            remaining_money = -total_expenses[0]["TOTAL"]
        else:
            remaining_money = 0
        return render_template("dashboard.html", month=month, year=year, total_income=total_income[0]["TOTAL"], total_expenses=total_expenses[0]["TOTAL"], total_savings=total_savings[0]["TOTAL"], remaining_money=remaining_money)
    return redirect("/")
@app.route("/income", methods=["GET", "POST"])
@login_required
def income():
    if request.method == "POST":
        # Get things input (string)
        name = request.form.get("name")
        amount = request.form.get("amount")
        date = request.form.get("date")
        if name and amount and date:

            # date format is year-month-day
            date = date.rstrip().split("-")
            day = int(date[2])
            month = int(date[1])
            year = int(date[0])
            amount = float(amount)

            # INSERT INTO income
            db.execute("INSERT INTO income (user_id, name, amount, day, month, year) VALUES (?, ?, ?, ?, ?, ?)", session["user_id"], name, amount, day, month, year)

            # UPDATE remaining money (cong income vao)
            db.execute("UPDATE remaining_money SET amount = amount + ? WHERE user_id = ?", amount, session["user_id"])
        return redirect("/income")
    else:
        # Display all income sources and TOTAL (ORDER by year, month, day)
        income_sources = db.execute("SELECT * FROM income WHERE user_id = ? ORDER BY year, month, day", session["user_id"])
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ?", session["user_id"])
        return render_template("income.html", income_sources=income_sources, TOTAL=TOTAL[0]["TOTAL"])

@app.route("/income_sheet", methods=["POST"])
@login_required
def income_sheet():
    # Get date input (string)
    day = request.form.get("day")
    month = request.form.get("month")
    year = request.form.get("year")
    if day and month and year:
        day = int(day)
        month = int(month)
        year = int(year)
        # Display income and TOTAL based on date 
        income_sources1 = db.execute("SELECT * FROM income WHERE user_id = ? and day = ? and month = ? and year = ?", session["user_id"], day, month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ? and day = ? and month = ? and year = ?", session["user_id"], day, month, year)
        return render_template("income_sheet.html", day=day, month=month, year=year, income_sources1=income_sources1, TOTAL=TOTAL[0]["TOTAL"])
    elif month and year:
        month = int(month)
        year = int(year)
        # Display income (ORDER BY day) and TOTAL based on date 
        income_sources1 = db.execute("SELECT * FROM income WHERE user_id = ? and month = ? and year = ? ORDER BY day", session["user_id"], month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        return render_template("income_sheet.html", month=month, year=year, income_sources1=income_sources1, TOTAL=TOTAL[0]["TOTAL"])
    elif year:
        year = int(year)
        # Display income (ORDER BY month, day) and TOTAL based on date 
        income_sources1 = db.execute("SELECT * FROM income WHERE user_id = ? and year = ? ORDER BY month, day", session["user_id"], year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM income WHERE user_id = ? and year = ?", session["user_id"], year)
        return render_template("income_sheet.html", year=year, income_sources1=income_sources1, TOTAL=TOTAL[0]["TOTAL"])
    else:
        return redirect("/income")

@app.route("/delete_income", methods=["POST"])
@login_required
def delete_income():
    delete_id = request.form.get("delete_id")
    if delete_id:
        # Query the income amount that deleted
        income_amount_deleted = db.execute("SELECT amount FROM income WHERE user_id = ? and id = ?", session["user_id"], delete_id)
        # UPDATE remaining money (tru income bi xoa)
        db.execute("UPDATE remaining_money SET amount = amount - ? WHERE user_id = ?", income_amount_deleted[0]["amount"], session["user_id"])
        # DELETE income
        db.execute("DELETE FROM income WHERE user_id = ? and id = ?", session["user_id"], delete_id)
        return redirect("/income")


@app.route("/expenses", methods=["GET", "POST"])
@login_required
def expenses():
    if request.method == "POST":
        # Get things input (string)
        name = request.form.get("name")
        amount = request.form.get("amount")
        date = request.form.get("date")
        if name and amount and date:
            date = date.rstrip().split("-")
            day = int(date[2])
            month = int(date[1])
            year = int(date[0])
            amount = float(amount)
            # INSERT INTO expenses
            db.execute("INSERT INTO expenses (user_id, name, amount, type, day, month, year) VALUES (?, ?, ?, ?, ?, ?, ?)", session["user_id"], name, amount, "None", day, month, year)
            # UPDATE remaining money (tru expenses ra)
            db.execute("UPDATE remaining_money SET amount = amount - ? WHERE user_id = ?", amount, session["user_id"])
        return redirect("/expenses")
    else:
        # Display all expenses (ORDER BY year, month, day)
        expenses = db.execute("SELECT * FROM expenses WHERE user_id = ? ORDER BY year, month, day", session["user_id"])
        # Display MUST_HAVE, NICE_TO_HAVE, WASTED, TOTAL
        MUST_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ?", session["user_id"], "Must have")
        NICE_TO_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ?", session["user_id"], "Nice to have")
        WASTED = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ?", session["user_id"], "Wasted")
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ?", session["user_id"])
        # Display expenses that have not been catagorized
        expenses1 = db.execute("SELECT * FROM expenses WHERE user_id = ? and type = ? ORDER BY year, month, day", session["user_id"], "None")
        return render_template("expenses.html", expenses=expenses, MUST_HAVE=MUST_HAVE[0]["TOTAL"], NICE_TO_HAVE=NICE_TO_HAVE[0]["TOTAL"], WASTED=WASTED[0]["TOTAL"], TOTAL=TOTAL[0]["TOTAL"], expenses1=expenses1)

@app.route("/expenses_sheet", methods=["POST"])
@login_required
def expenses_sheet():
    # Get things input (string)
    day = request.form.get("day")
    month = request.form.get("month")
    year = request.form.get("year")
    if day and month and year:
        day = int(day)
        month = int(month)
        year = int(year)
        # Display expenses based on date
        expenses1 = db.execute("SELECT * FROM expenses WHERE user_id = ? and day = ? and month = ? and year = ?", session["user_id"], day, month, year)
        MUST_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and day = ? and month = ? and year = ?", session["user_id"], "Must have", day, month, year)
        NICE_TO_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and day = ? and month = ? and year = ?", session["user_id"], "Nice to have", day, month, year)
        WASTED = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and day = ? and month = ? and year = ?", session["user_id"], "Wasted", day, month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and day = ? and month = ? and year = ?", session["user_id"], day, month, year)
        return render_template("expenses_sheet.html", day=day, month=month, year=year, expenses1=expenses1, MUST_HAVE=MUST_HAVE[0]["TOTAL"], NICE_TO_HAVE=NICE_TO_HAVE[0]["TOTAL"], WASTED=WASTED[0]["TOTAL"], TOTAL=TOTAL[0]["TOTAL"])
    elif month and year:
        month = int(month)
        year = int(year)
        # Display expenses (ORDER BY day) based on date
        expenses1 = db.execute("SELECT * FROM expenses WHERE user_id = ? and month = ? and year = ? ORDER BY day", session["user_id"], month, year)
        MUST_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and month = ? and year = ?", session["user_id"], "Must have", month, year)
        NICE_TO_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and month = ? and year = ?", session["user_id"], "Nice to have", month, year)
        WASTED = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and month = ? and year = ?", session["user_id"], "Wasted", month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        return render_template("expenses_sheet.html", month=month, year=year, expenses1=expenses1, MUST_HAVE=MUST_HAVE[0]["TOTAL"], NICE_TO_HAVE=NICE_TO_HAVE[0]["TOTAL"], WASTED=WASTED[0]["TOTAL"], TOTAL=TOTAL[0]["TOTAL"])
    elif year:
        year = int(year)
        # Display expenses (ORDER BY month, day) based on date
        expenses1 = db.execute("SELECT * FROM expenses WHERE user_id = ? and year = ? ORDER BY month, day", session["user_id"], year)
        MUST_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and year = ?", session["user_id"], "Must have", year)
        NICE_TO_HAVE = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and year = ?", session["user_id"], "Nice to have", year)
        WASTED = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and type = ? and year = ?", session["user_id"], "Wasted", year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM expenses WHERE user_id = ? and year = ?", session["user_id"], year)
        return render_template("expenses_sheet.html", year=year, expenses1=expenses1, MUST_HAVE=MUST_HAVE[0]["TOTAL"], NICE_TO_HAVE=NICE_TO_HAVE[0]["TOTAL"], WASTED=WASTED[0]["TOTAL"], TOTAL=TOTAL[0]["TOTAL"])
    else:
        return redirect("/expenses")


@app.route("/delete_expenses", methods=["POST"])
@login_required
def delete_expenses():
    delete_id = request.form.get("delete_id")
    if delete_id:
        # Query the amount of expense that's deleted 
        expense_amount_deleted = db.execute("SELECT amount FROM expenses WHERE user_id = ? and id = ?", session["user_id"], delete_id)
        # UPDATE remaining money (cong expenses da xoa vao)
        db.execute("UPDATE remaining_money SET amount = amount + ? WHERE user_id = ?", expense_amount_deleted[0]["amount"], session["user_id"])
        # DELETE savings
        db.execute("DELETE FROM expenses WHERE user_id = ? and id = ?", session["user_id"], delete_id)
        return redirect("/expenses")

@app.route("/catagorize_expenses", methods=["POST"])
@login_required
def catagorize_expenses():
    catagorize_id = request.form.get("catagorize_id")
    type = request.form.get("type")
    if catagorize_id:
        db.execute("UPDATE expenses SET type = ? WHERE user_id = ? and id = ?", type, session["user_id"], catagorize_id)
        return redirect("/expenses")

@app.route("/saving_funds", methods=["GET", "POST"])
@login_required
def saving_funds():
    # Get things input (string)
    if request.method == "POST":
        name = request.form.get("name")
        target = request.form.get("target")
        date = request.form.get("date")
        if name and target and date:
            date = date.rstrip().split("-")
            day = int(date[2])
            month = int(date[1])
            year = int(date[0])
            target = float(target)
            # INSERT INTO funds
            db.execute("INSERT INTO funds (user_id, name, target, progress, day, month, year) VALUES (?, ?, ?, ?, ?, ?, ?)", session["user_id"], name, target, 0, day, month, year)
            return redirect("/saving_funds")
        return redirect("/saving_funds")
    else:
        # Display the remaing_money
        remaining_money = db.execute("SELECT amount from remaining_money WHERE user_id = ?", session["user_id"])
        # Display funds (ORDER BY year, month, day)
        funds = db.execute("SELECT * FROM funds WHERE user_id = ? ORDER BY year, month, day", session["user_id"])
        # Display savings (ORDER BY year, month, day)
        savings = db.execute("SELECT savings.id, savings.amount, funds.name AS fund, savings.day, savings.month, savings.year FROM savings, funds WHERE savings.fund_id = funds.id and savings.user_id = ? ORDER BY savings.year, savings.month, savings.day", session["user_id"])
        # Display TOTAL of savings
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ?;", session["user_id"])
        return render_template("saving_funds.html", remaining_money=remaining_money[0]["amount"], funds=funds, savings=savings, TOTAL=TOTAL[0]["TOTAL"])

@app.route("/add_saving", methods=["POST"])
@login_required
def add_saving():
    # Get things input (string)
    fund_id = request.form.get("fund")
    amount = request.form.get("amount")
    date = request.form.get("date")
    if fund_id and amount and date:
        date = date.rstrip().split("-")
        day = int(date[2])
        month = int(date[1])
        year = int(date[0])
        amount = float(amount)
        fund_id = int(fund_id)
        # Make sure amount <= remaining_money
        remaining_money = db.execute("SELECT amount FROM remaining_money WHERE user_id = ?", session["user_id"])
        if amount <= remaining_money[0]["amount"]:

            # Make sure not to exceed the target of funds (if amount + progress > target -> amount = target - progress)
            fund = db.execute("SELECT * FROM funds WHERE user_id = ? and id = ?", session["user_id"], fund_id)
            if fund[0]["progress"] + amount > fund[0]["target"]:
                amount = fund[0]["target"] - fund[0]["progress"]

                # INSERT saving
                db.execute("INSERT INTO savings (user_id, fund_id, amount, day, month, year) VALUES (?, ?, ?, ?, ?, ?)", session["user_id"], fund_id, amount, day, month, year)

                # UPDATE progress
                db.execute("UPDATE funds SET progress = progress + ? WHERE user_id = ? and id = ?", amount, session["user_id"], fund_id)

                # UPDATE remaining money (tru saving)
                db.execute("UPDATE remaining_money SET amount = amount - ? WHERE user_id = ?", amount, session["user_id"])
                return redirect("/saving_funds")
            # INSERT saving
            db.execute("INSERT INTO savings (user_id, fund_id, amount, day, month, year) VALUES (?, ?, ?, ?, ?, ?)", session["user_id"], fund_id, amount, day, month, year)

            # UPDATE progress
            db.execute("UPDATE funds SET progress = progress + ? WHERE user_id = ? and id = ?", amount, session["user_id"], fund_id)

            # UPDATE remaining money (tru saving)
            db.execute("UPDATE remaining_money SET amount = amount - ? WHERE user_id = ?", amount, session["user_id"])
            return redirect("/saving_funds")
        return redirect("/saving_funds")
    return redirect("/saving_funds")

@app.route("/savings_sheet", methods=["POST"])
@login_required
def savings_sheet():
    day = request.form.get("day")
    month = request.form.get("month")
    year = request.form.get("year")
    if day and month and year:
        day = int(day)
        month = int(month)
        year = int(year)
        # Display savings based on date
        savings = db.execute("SELECT savings.id, savings.amount, funds.name AS fund, savings.day, savings.month, savings.year FROM savings, funds WHERE savings.fund_id = funds.id and savings.user_id = ? and savings.day = ? and savings.month = ? and savings.year = ?", session["user_id"], day, month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ? and day = ? and month = ? and year = ?", session["user_id"], day, month, year)
        return render_template("savings_sheet.html", day=day, month=month, year=year, savings=savings, TOTAL=TOTAL[0]["TOTAL"])
    elif month and year:
        month = int(month)
        year = int(year)
        # Display savings (ORDER BY day) based on date
        savings = db.execute("SELECT savings.id, savings.amount, funds.name AS fund, savings.day, savings.month, savings.year FROM savings, funds WHERE savings.fund_id = funds.id and savings.user_id = ? and savings.month = ? and savings.year = ? ORDER BY savings.day", session["user_id"], month, year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ? and month = ? and year = ?", session["user_id"], month, year)
        return render_template("savings_sheet.html", month=month, year=year, savings=savings, TOTAL=TOTAL[0]["TOTAL"])
    elif year:
        year = int(year)
        # Display savings (ORDER BY month, day) based on date
        savings = db.execute("SELECT savings.id, savings.amount, funds.name AS fund, savings.day, savings.month, savings.year FROM savings, funds WHERE savings.fund_id = funds.id and savings.user_id = ? and savings.year = ? ORDER BY savings.month, savings.day", session["user_id"], year)
        TOTAL = db.execute("SELECT SUM(amount) AS TOTAL FROM savings WHERE user_id = ? and year = ?", session["user_id"], year)
        return render_template("savings_sheet.html", year=year, savings=savings, TOTAL=TOTAL[0]["TOTAL"])
    else:
        return redirect("/saving_funds")

@app.route("/delete_funds", methods=["POST"])
@login_required
def delete_funds():
    delete_fund_id = request.form.get("delete_fund_id")
    if delete_fund_id:
        # UPDATE remaining money (cong vao cac saving bi xoa)
        amount_savings_deleted = db.execute("SELECT amount FROM savings WHERE user_id = ? and fund_id = ?", session["user_id"], delete_fund_id)
        for amount_saving_deleted in amount_savings_deleted:
            db.execute("UPDATE remaining_money SET amount = amount + ? WHERE user_id = ?", amount_saving_deleted["amount"], session["user_id"])

        db.execute("DELETE FROM savings WHERE user_id = ? and fund_id = ?", session["user_id"], delete_fund_id)
        db.execute("DELETE FROM funds WHERE user_id = ? and id = ?", session["user_id"], delete_fund_id)
        return redirect("/saving_funds")

@app.route("/delete_savings", methods=["POST"])
@login_required
def delete_savings():
    delete_saving_id = request.form.get("delete_saving_id")
    if delete_saving_id:
        saving = db.execute("SELECT fund_id, amount from savings WHERE user_id = ? and id = ?", session["user_id"], delete_saving_id )
        db.execute("UPDATE funds SET progress = progress - ? WHERE user_id = ? and id = ?", saving[0]["amount"], session["user_id"], saving[0]["fund_id"])
        # UPDATE remaining money (cong vao saving bi xoa)
        db.execute("UPDATE remaining_money SET amount = amount + ? WHERE user_id = ?", saving[0]["amount"], session["user_id"])
        db.execute("DELETE FROM savings WHERE user_id = ? and id = ?", session["user_id"], delete_saving_id)
        return redirect("/saving_funds")

# Reuse from Problem Set 9
@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")

# Reuse from Problem Set 9
@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

# Reuse from Problem Set 9
@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # Handle empty field
        if not username:
            return apology("Miss username")
        elif not password:
            return apology("Miss username")
        elif not confirmation:
            return apology("Miss confirmation")

        # Make sure password == confirmation
        if password == confirmation:
            # username is UNIQUE -> it will raise ValueError if it is duplicated
            try:
                db.execute("INSERT INTO users (hash, username) VALUES (?, ?)",
                           generate_password_hash(password), username)
            except ValueError:
                return apology("Invalid Username/Password")
        else:
            return apology("Reconfirm Password")
    return render_template("register.html")

if __name__ == '__main__':
    app.run(debug=True)



