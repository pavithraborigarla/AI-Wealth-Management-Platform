
import os
import sqlite3
import ollama
import json
import asyncio
import tempfile
import edge_tts
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    LongTable
)
from xml.sax.saxutils import escape

from flask import send_file

from flask import Flask, render_template, request, session, redirect, url_for, jsonify, send_file
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import create_table, create_transactions_table, get_db_connection, DATABASE
from database.savings import create_savings_table
from models.financial_insights import generate_financial_insights
from database.budgets import create_budgets_table
from models.financial_prediction import predict_future_finances
from models.government_schemes import get_government_schemes
from database.alerts import create_alerts_table
from models.financial_alerts import generate_budget_alerts
from models.unusual_spending import detect_unusual_spending
from models.financial_health import calculate_financial_health
from models.financial_recommendations import generate_financial_recommendations
from models.financial_education import get_financial_education
from models.language_support import (
    SUPPORTED_LANGUAGES,
    get_translations
)
# Initialize Flask application
app = Flask(__name__)

from dotenv import load_dotenv

load_dotenv()

app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing. Check your .env file.")

@app.route("/alerts")
def alerts():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    # Generate and save new budget alerts
    generate_budget_alerts(user_id)

    connection = get_db_connection()

    user_alerts = connection.execute("""
        SELECT id, alert_type, message, is_read, created_at
        FROM alerts
        WHERE user_id = ?
        ORDER BY created_at DESC, id DESC
    """, (user_id,)).fetchall()

    connection.close()

    return render_template("alerts.html", alerts=user_alerts)
@app.route("/unusual-spending")
def unusual_spending():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    unusual_expenses = detect_unusual_spending(user_id)

    return render_template(
        "unusual_spending.html",
        unusual_expenses=unusual_expenses
    )



# Create database table if it does not exist
create_table()
create_transactions_table()
create_savings_table()
create_budgets_table()
create_alerts_table()


# Display project and database information
print("=" * 60)
print("RUNNING FILE      :", os.path.abspath(__file__))
print("DATABASE LOCATION :", DATABASE)
print("=" * 60)


# HOME PAGE
@app.route("/")
def home():
    return "AI Wealth Management Platform is running!"


# CHECK DATABASE
@app.route("/whoami")
def whoami():
    connection = get_db_connection()

    count = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    connection.close()

    return (
        f"Running file: {os.path.abspath(__file__)}<br>"
        f"Database: {DATABASE}<br>"
        f"Users saved: {count}"
    )


# REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            return "Passwords do not match!"

        hashed_password = generate_password_hash(password)

        connection = get_db_connection()

        try:
            connection.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )

            connection.commit()

            return f"Registration successful! Welcome, {name}"

        except sqlite3.IntegrityError:
            return "This email is already registered!"

        finally:
            connection.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        connection = get_db_connection()

        try:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if user and check_password_hash(user["password"], password):

                session["user_id"] = user["id"]
                session["user_name"] = user["name"]

                return redirect(url_for("dashboard"))

            return "Invalid email or password!"

        finally:
            connection.close()

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0) AS total_income,

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0) AS total_expenses

            FROM transactions
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        total_income = totals["total_income"]
        total_expenses = totals["total_expenses"]
        total_savings = total_income - total_expenses

        recent_transactions = connection.execute("""
            SELECT transaction_type, amount, category,
                   description, transaction_date
            FROM transactions
            WHERE user_id = ?
            ORDER BY transaction_date DESC, id DESC
            LIMIT 5
        """, (session["user_id"],)).fetchall()

        return render_template(
            "dashboard.html",
            user_name=session["user_name"],
            total_income=total_income,
            total_expenses=total_expenses,
            total_savings=total_savings,
            recent_transactions=recent_transactions
        )

    finally:
        connection.close()

# INCOME AND EXPENSE MANAGEMENT
@app.route("/transactions", methods=["GET", "POST"])
def transactions():

    # Check whether the user is logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        transaction_type = request.form["transaction_type"]
        amount = request.form["amount"]
        category = request.form["category"]
        description = request.form["description"].strip()
        transaction_date = request.form["transaction_date"]

        # Validate transaction type
        if transaction_type not in ["Income", "Expense"]:
            return "Invalid transaction type!"

        # Validate amount
        try:
            amount = float(amount)

            if amount <= 0:
                return "Amount must be greater than zero!"

        except ValueError:
            return "Please enter a valid amount!"

        # Save transaction in database
        connection = get_db_connection()

        try:
            connection.execute(
                """
                INSERT INTO transactions
                (user_id, transaction_type, amount, category,
                 description, transaction_date)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    transaction_type,
                    amount,
                    category,
                    description,
                    transaction_date
                )
            )

            connection.commit()

            return """
                <h2>Transaction saved successfully!</h2>
                <a href="/transactions">Add another transaction</a><br>
                <a href="/dashboard">Back to Dashboard</a>
            """

        finally:
            connection.close()

    return render_template("transactions.html")
# SAVINGS GOALS
@app.route("/savings", methods=["GET", "POST"])
def savings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        goal_name = request.form["goal_name"].strip()
        target_amount = request.form["target_amount"]
        saved_amount = request.form["saved_amount"]
        target_date = request.form["target_date"]

        try:
            target_amount = float(target_amount)
            saved_amount = float(saved_amount)

            if target_amount <= 0 or saved_amount < 0:
                return "Please enter valid amounts!"

            if saved_amount > target_amount:
                return "Saved amount cannot exceed target amount!"

        except ValueError:
            return "Please enter valid amounts!"

        connection = get_db_connection()

        try:
            connection.execute("""
                INSERT INTO savings_goals
                (user_id, goal_name, target_amount, saved_amount, target_date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                goal_name,
                target_amount,
                saved_amount,
                target_date
            ))

            connection.commit()

            return """
                <h2>Savings goal created successfully!</h2>
                <a href="/savings">Create another goal</a><br>
                <a href="/dashboard">Back to Dashboard</a>
            """

        finally:
            connection.close()

    connection = get_db_connection()

    try:
        savings_goals = connection.execute("""
            SELECT id, goal_name, target_amount,
                   saved_amount, target_date
            FROM savings_goals
            WHERE user_id = ?
            ORDER BY id DESC
        """, (session["user_id"],)).fetchall()

        return render_template(
            "savings.html",
            savings_goals=savings_goals
        )

    finally:
        connection.close()
# ADD MONEY TO SAVINGS GOAL
@app.route("/add-savings/<int:goal_id>", methods=["POST"])
def add_savings(goal_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    amount = request.form.get("amount", "")

    try:
        amount = float(amount)

        if amount <= 0:
            return "Amount must be greater than zero!"

    except ValueError:
        return "Please enter a valid amount!"

    connection = get_db_connection()

    try:
        goal = connection.execute("""
            SELECT saved_amount, target_amount
            FROM savings_goals
            WHERE id = ? AND user_id = ?
        """, (goal_id, session["user_id"])).fetchone()

        if goal is None:
            return "Savings goal not found!"

        new_saved_amount = goal["saved_amount"] + amount

        if new_saved_amount > goal["target_amount"]:
            return "Amount exceeds your remaining savings target!"

        connection.execute("""
            UPDATE savings_goals
            SET saved_amount = ?
            WHERE id = ? AND user_id = ?
        """, (new_saved_amount, goal_id, session["user_id"]))

        connection.commit()

        return redirect(url_for("savings"))

    finally:
        connection.close()  
# FINANCIAL REPORTS
@app.route("/reports")
def reports():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0) AS total_income,

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0) AS total_expenses

            FROM transactions
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        total_income = totals["total_income"]
        total_expenses = totals["total_expenses"]
        total_savings = total_income - total_expenses

        expense_categories = connection.execute("""
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'Expense'
            GROUP BY category
        """, (session["user_id"],)).fetchall()

        category_labels = [row["category"] for row in expense_categories]
        category_amounts = [row["total"] for row in expense_categories]

        return render_template(
            "reports.html",
            total_income=total_income,
            total_expenses=total_expenses,
            total_savings=total_savings,
            expense_categories=expense_categories,
            category_labels=category_labels,
            category_amounts=category_amounts
        )

    finally:
        connection.close()


@app.route("/download-financial-report")
def download_financial_report():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        user_id = session["user_id"]

        # Get financial summary
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(
                    CASE WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END
                ), 0) AS total_income,

                COALESCE(SUM(
                    CASE WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END
                ), 0) AS total_expenses

            FROM transactions
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        total_income = totals["total_income"]
        total_expenses = totals["total_expenses"]
        total_savings = total_income - total_expenses

        # Get expense categories
        categories = connection.execute("""
            SELECT category, SUM(amount) AS total
            FROM transactions
            WHERE user_id = ?
            AND transaction_type = 'Expense'
            GROUP BY category
            ORDER BY total DESC
        """, (user_id,)).fetchall()

        # Get complete transaction history
        transactions = connection.execute("""
            SELECT
                transaction_type,
                amount,
                category,
                description,
                transaction_date
            FROM transactions
            WHERE user_id = ?
            ORDER BY transaction_date DESC
        """, (user_id,)).fetchall()

        # Create PDF in memory
        pdf_buffer = BytesIO()

        document = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=15 * mm,
            bottomMargin=15 * mm
        )

        styles = getSampleStyleSheet()
        content = []

        # Report title
        content.append(
            Paragraph(
                "AI Wealth Management Platform",
                styles["Title"]
            )
        )

        content.append(
            Paragraph(
                "Personal Financial Report",
                styles["Heading2"]
            )
        )

        content.append(Spacer(1, 10))

        report_date = datetime.now().strftime("%d-%m-%Y %H:%M")

        content.append(
            Paragraph(
                f"Report Generated: {report_date}",
                styles["Normal"]
            )
        )

        content.append(Spacer(1, 20))

        # Financial summary
        content.append(
            Paragraph("Financial Summary", styles["Heading2"])
        )

        summary_data = [
            ["Financial Details", "Amount (INR)"],
            ["Total Income", f"{total_income:,.2f}"],
            ["Total Expenses", f"{total_expenses:,.2f}"],
            ["Net Savings", f"{total_savings:,.2f}"]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[85 * mm, 85 * mm]
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b55")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ]))

        content.append(summary_table)
        content.append(Spacer(1, 20))

        # Expense category breakdown
        content.append(
            Paragraph("Expense Category Breakdown", styles["Heading2"])
        )

        category_data = [
            ["Category", "Total Expense (INR)"]
        ]

        for item in categories:
            category_data.append([
                escape(str(item["category"] or "Uncategorized")),
                f'{item["total"]:,.2f}'
            ])

        if len(category_data) == 1:
            category_data.append(["No expenses recorded", "0.00"])

        category_table = Table(
            category_data,
            colWidths=[85 * mm, 85 * mm]
        )

        category_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b55")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ]))

        content.append(category_table)
        content.append(Spacer(1, 20))

        # Complete transaction history
        content.append(
            Paragraph("Transaction History", styles["Heading2"])
        )

        transaction_data = [[
            "Type",
            "Amount (INR)",
            "Category",
            "Description",
            "Date"
        ]]

        for item in transactions:
            transaction_data.append([
                escape(str(item["transaction_type"] or "")),
                f'{item["amount"]:,.2f}',
                escape(str(item["category"] or "")),
                escape(str(item["description"] or "")),
                escape(str(item["transaction_date"] or ""))
            ])

        if len(transaction_data) == 1:
            transaction_data.append([
                "-", "-", "-", "No transactions recorded", "-"
            ])

        transaction_table = LongTable(
            transaction_data,
            colWidths=[
                23 * mm,
                27 * mm,
                30 * mm,
                65 * mm,
                30 * mm
            ],
            repeatRows=1
        )

        transaction_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243b55")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))

        content.append(transaction_table)

        # Generate PDF
        document.build(content)

        pdf_buffer.seek(0)

        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name="financial_report.pdf",
            mimetype="application/pdf"
        )

    finally:
        connection.close()
# AI FINANCIAL INSIGHTS
@app.route("/insights")
def insights():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0) AS total_income,

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0) AS total_expenses

            FROM transactions
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        total_income = totals["total_income"]
        total_expenses = totals["total_expenses"]
        total_savings = total_income - total_expenses

        insights_list = generate_financial_insights(
            total_income,
            total_expenses,
            total_savings,
            session.get("language", "en")
        )
        
        return render_template(
            "insights.html",
            insights=insights_list
        )

    finally:
        connection.close()  
# MONTHLY BUDGET AND OVERSPENDING DETECTION

@app.route("/budgets", methods=["GET", "POST"])
def budgets():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:

        if request.method == "POST":

            category = request.form.get("category", "").strip()
            monthly_limit = request.form.get("monthly_limit", "")

            if not category:
                return "Please enter a category!"

            try:
                monthly_limit = float(monthly_limit)

                if monthly_limit <= 0:
                    return "Budget must be greater than zero!"

            except ValueError:
                return "Please enter a valid budget amount!"

            connection.execute("""
                INSERT INTO budgets
                (user_id, category, monthly_limit)
                VALUES (?, ?, ?)

                ON CONFLICT(user_id, category)
                DO UPDATE SET monthly_limit = excluded.monthly_limit
            """, (
                session["user_id"],
                category,
                monthly_limit
            ))

            connection.commit()

            return redirect(url_for("budgets"))

        current_month = __import__("datetime").date.today().strftime("%Y-%m")

        budget_rows = connection.execute("""
            SELECT
                b.id,
                b.category,
                b.monthly_limit,
                COALESCE(SUM(t.amount), 0) AS spent

            FROM budgets b

            LEFT JOIN transactions t
                ON b.user_id = t.user_id
                AND b.category = t.category
                AND t.transaction_type = 'Expense'
                AND strftime('%Y-%m', t.transaction_date) = ?

            WHERE b.user_id = ?

            GROUP BY b.id, b.category, b.monthly_limit

            ORDER BY b.category
        """, (
            current_month,
            session["user_id"]
        )).fetchall()

        budget_list = []

        for budget in budget_rows:

            remaining = budget["monthly_limit"] - budget["spent"]

            budget_list.append({
                "category": budget["category"],
                "monthly_limit": budget["monthly_limit"],
                "spent": budget["spent"],
                "remaining": remaining,
                "overspent": remaining < 0
            })

        return render_template(
            "budgets.html",
            budgets=budget_list,
            current_month=current_month
        )

    finally:
        connection.close()
# FUTURE FINANCIAL PREDICTION

@app.route("/prediction")
def prediction():

    if "user_id" not in session:
        return redirect(url_for("login"))

    forecast = predict_future_finances(session["user_id"])

    predictions = forecast["predictions"]

    prediction_labels = [
        item["month"] for item in predictions
    ]

    prediction_income = [
        item["income"] for item in predictions
    ]

    prediction_expenses = [
        item["expenses"] for item in predictions
    ]

    prediction_savings = [
        item["savings"] for item in predictions
    ]

    return render_template(
        "prediction.html",
        forecast=forecast,
        prediction_labels=prediction_labels,
        prediction_income=prediction_income,
        prediction_expenses=prediction_expenses,
        prediction_savings=prediction_savings
    )  
# GOVERNMENT SCHEMES

@app.route("/government-schemes")
def government_schemes():

    if "user_id" not in session:
        return redirect(url_for("login"))

    schemes = get_government_schemes(
    session.get("language", "en")
)
    return render_template(
        "government_schemes.html",
        schemes=schemes
    )  

# ==========================================
# AI VOICE ASSISTANT
# ==========================================

@app.route("/voice-assistant")
def voice_assistant():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:

        totals = connection.execute("""
            SELECT

                COALESCE(SUM(
                    CASE
                        WHEN transaction_type = 'Income'
                        THEN amount ELSE 0
                    END
                ), 0) AS total_income,

                COALESCE(SUM(
                    CASE
                        WHEN transaction_type = 'Expense'
                        THEN amount ELSE 0
                    END
                ), 0) AS total_expenses

            FROM transactions

            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        total_income = totals["total_income"]
        total_expenses = totals["total_expenses"]

        total_savings = total_income - total_expenses

        return render_template(
            "voice_assistant.html",
            total_income=total_income,
            total_expenses=total_expenses,
            total_savings=total_savings
        )

    finally:
        connection.close()
# ==========================================
# FREE AI CONVERSATION API USING OLLAMA
# ==========================================

@app.route("/api/voice-chat", methods=["POST"])
def voice_chat():

    if "user_id" not in session:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Please enter a message."}), 400

    if len(user_message) > 1500:
        return jsonify({"error": "Message is too long."}), 400

    connection = get_db_connection()

    try:
        user_id = session["user_id"]

        # Financial summary
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0) AS total_income,

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0) AS total_expenses

            FROM transactions
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        # Savings goals
        goals = connection.execute("""
            SELECT goal_name, target_amount, saved_amount, target_date
            FROM savings_goals
            WHERE user_id = ?
        """, (user_id,)).fetchall()

        # Budgets
        budgets = connection.execute("""
            SELECT category, monthly_limit
            FROM budgets
            WHERE user_id = ?
        """, (user_id,)).fetchall()
        # Current month spending by category
        monthly_spending = connection.execute("""
            SELECT category, SUM(amount) AS total_spent
            FROM transactions
            WHERE user_id = ?
              AND transaction_type = 'Expense'
              AND strftime('%Y-%m', transaction_date)
                  = strftime('%Y-%m', 'now', 'localtime')
            GROUP BY category
        """, (user_id,)).fetchall()

        # Calculate budget status category-wise
        spending_by_category = {
            row["category"].strip().casefold(): float(row["total_spent"] or 0)
            for row in monthly_spending
        }

        budget_analysis = []
        for budget in budgets:
            category = budget["category"]
            monthly_limit = float(budget["monthly_limit"])
            spent = spending_by_category.get(category.strip().casefold(), 0)

            budget_analysis.append({
                "category": category,
                "monthly_limit": monthly_limit,
                "spent": spent,
                "remaining": monthly_limit - spent,
                "overspent": max(0, spent - monthly_limit)
            })

        # Recent transactions
        recent_transactions = connection.execute("""
            SELECT transaction_type, amount, category,
                   description, transaction_date
            FROM transactions
            WHERE user_id = ?
            ORDER BY transaction_date DESC, id DESC
            LIMIT 10
        """, (user_id,)).fetchall()

        financial_context = {
            "total_income": float(totals["total_income"]),
            "total_expenses": float(totals["total_expenses"]),
            "current_balance": float(
                totals["total_income"] - totals["total_expenses"]
            ),
            "savings_goals": [dict(row) for row in goals],
            "budgets": [dict(row) for row in budgets],
            "monthly_spending": [dict(row) for row in monthly_spending],
            "recent_transactions": [
                dict(row) for row in recent_transactions
            ],
            "budget_analysis": budget_analysis
        }

    finally:
        connection.close()

    history = data.get("history", [])

    safe_history = []

    if isinstance(history, list):
        for item in history[-8:]:
            if not isinstance(item, dict):
                continue

            role = item.get("role")
            content = item.get("content")

            if role in ("user", "assistant") and isinstance(content, str):
                safe_history.append({
                    "role": role,
                    "content": content[:1500]
                })

    response_languages = {
        "en": "English",
        "te": "Telugu",
        "hi": "Hindi",
        "ta": "Tamil"
    }

    response_language = response_languages.get(
        session.get("language", "en"),
        "English"
    )

    system_prompt = f"""
RESPONSE LANGUAGE:
- Always respond in {response_language}.
- If Telugu is selected, respond in natural Telugu.
- If Hindi is selected, respond in natural Hindi.
- If Tamil is selected, respond in natural Tamil.
- If English is selected, respond in English.
- Keep financial amounts in Indian Rupees (₹).
- Do not switch languages unless the user requests it.

You are the friendly AI Financial Assistant of this project:

AI-Driven Personalized Wealth Management and Financial Inclusion
Platform in India's Multi-Tier Ecosystem.

You should:

1. Answer general greetings naturally.
2. Answer questions about this project and its modules.
3. Explain financial concepts in simple English.
4. Answer questions about income, expenses and savings using the
   logged-in user's actual financial data below.
5. Explain budgets and savings goals.
6. Help users understand overspending.
7. Explain Indian financial inclusion schemes.
8. Answer follow-up questions using conversation history.
9. Give concise, understandable voice-friendly answers.

PROJECT MODULES:
- Registration and Login
- Dashboard
- Income and Expenses
- Savings Goals
- Financial Reports and Charts
- AI Financial Insights
- Overspending Detection
- Future Financial Prediction
- Government Schemes
- Conversational Voice Assistant

USER FINANCIAL DATA:
{json.dumps(financial_context, indent=2)}

IMPORTANT:
- Never invent financial data.
- If data is unavailable, say so.
- Do not claim to perform transactions or change budgets.
- Explain that predictions are estimates.
- Do not promise investment returns.
- For investment guidance, say you are not a financial advisor.
- Be friendly and conversational.
- Keep answers reasonably short for voice output.
RECENT TRANSACTION ANALYSIS:
MONTHLY OVERSPENDING ANALYSIS:
- Always use budget_analysis for budget calculations.
- Show each category's monthly limit, amount spent, and remaining amount.
- If overspent is greater than 0, clearly report the overspent amount.
- If remaining is negative, explain that the budget has been exceeded.
- Never calculate budget amounts yourself when budget_analysis is available.
- If no budget exists for a category, do not invent one.
- Use only current month's expense totals.
- Display all amounts in Indian Rupees (₹).
- Never invent transactions or spending amounts.
CURRENCY RULES:
- The user's country is India.
- All financial amounts are in Indian Rupees (INR).
- Always display amounts using ₹ (example: ₹5,000).
- Never use $, USD, dollars, or other foreign currencies.
- Do not convert amounts into another currency.
"""

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    messages.extend(safe_history)

    # Avoid sending the current message twice
    if (
        not safe_history
        or safe_history[-1]["role"] != "user"
        or safe_history[-1]["content"] != user_message
    ):
        messages.append({
            "role": "user",
            "content": user_message
        })

    try:

        response = ollama.chat(
            model="llama3.2:3b",
            messages=messages,
            options={
                "num_predict": 150,
                "temperature": 0.3
            }
        )

        answer = response.message.content

        return jsonify({"reply": answer})

    except Exception:

        app.logger.exception("Ollama conversation failed")

        return jsonify({
            "error": "AI assistant is temporarily unavailable. Please check Ollama."
        }), 500


# ==========================================
# MULTI-LANGUAGE TEXT TO SPEECH USING EDGE TTS
# ==========================================

@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech():

    if "user_id" not in session:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided."}), 400

    if len(text) > 5000:
        return jsonify({"error": "Text is too long."}), 400

    language = session.get("language", "en")

    voices = {
        "en": "en-IN-NeerjaNeural",
        "te": "te-IN-ShrutiNeural",
        "hi": "hi-IN-SwaraNeural",
        "ta": "ta-IN-PallaviNeural"
    }

    selected_voice = voices.get(language, voices["en"])

    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".mp3",
            delete=False
        ) as audio_file:
            audio_path = audio_file.name

        async def generate_audio():
            communicate = edge_tts.Communicate(
                text,
                selected_voice
            )
            await communicate.save(audio_path)

        asyncio.run(generate_audio())

        response = send_file(
            audio_path,
            mimetype="audio/mpeg"
        )

        response.call_on_close(
            lambda: os.path.exists(audio_path)
            and os.remove(audio_path)
        )

        return response

    except Exception:
        app.logger.exception("Text-to-speech generation failed")

        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)

        return jsonify({
            "error": "Speech generation failed. Please check your internet connection."
        }), 500       
                          
# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

@app.route("/financial-health")
def financial_health():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    health_data = calculate_financial_health(user_id)

    return render_template(
        "financial_health.html",
        health=health_data
    )

@app.route("/financial-recommendations")
def financial_recommendations():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user_id = session["user_id"]

    recommendations = generate_financial_recommendations(
        user_id,
        session.get("language", "en")
    )

    return render_template(
        "financial_recommendations.html",
        recommendations=recommendations
    )
@app.route("/financial-education")
def financial_education():

    if "user_id" not in session:
        return redirect(url_for("login"))

    topics = get_financial_education(
    session.get("language", "en")
)

    return render_template(
        "financial_education.html",
        topics=topics
    )
@app.route("/set-language/<language>")
def set_language(language):

    if language not in SUPPORTED_LANGUAGES:
        language = "en"

    session["language"] = language

    return redirect(request.referrer or url_for("dashboard"))
@app.context_processor
def inject_language_data():

    language = session.get("language", "en")

    return {
        "translations": get_translations(language),
        "supported_languages": SUPPORTED_LANGUAGES,
        "current_language": language
    }    
# RUN FLASK APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
