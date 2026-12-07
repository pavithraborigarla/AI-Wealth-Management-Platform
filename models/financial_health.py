from database.db import get_db_connection


def calculate_financial_health(user_id):

    connection = get_db_connection()

    # Get current month's income and expenses
    result = connection.execute("""
        SELECT
            SUM(CASE WHEN transaction_type = 'Income'
                THEN amount ELSE 0 END) AS total_income,

            SUM(CASE WHEN transaction_type = 'Expense'
                THEN amount ELSE 0 END) AS total_expenses

        FROM transactions
        WHERE user_id = ?
          AND strftime('%Y-%m', transaction_date)
              = strftime('%Y-%m', 'now', 'localtime')
    """, (user_id,)).fetchone()

    total_income = float(result["total_income"] or 0)
    total_expenses = float(result["total_expenses"] or 0)

    # Calculate savings
    if total_income > 0:
        savings_rate = (
            (total_income - total_expenses) / total_income
        ) * 100
    else:
        savings_rate = 0

    # Calculate savings score (40 points)
    savings_score = min(max(savings_rate, 0), 40)

    # Calculate expense management score (30 points)
    if total_income > 0:
        expense_ratio = total_expenses / total_income
        expense_score = max(0, 30 - (expense_ratio * 30))
    else:
        expense_score = 0

    # Calculate budget management score (30 points)
    budget_result = connection.execute("""
        SELECT COUNT(*) AS total_budgets
        FROM budgets
        WHERE user_id = ?
    """, (user_id,)).fetchone()

    total_budgets = budget_result["total_budgets"]

    if total_budgets > 0:
        budget_score = 30
    else:
        budget_score = 0

    # Final score
    health_score = round(
        savings_score + expense_score + budget_score
    )

    connection.close()

    return {
        "health_score": health_score,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "savings_rate": round(savings_rate, 2),
        "savings_score": round(savings_score, 2),
        "expense_score": round(expense_score, 2),
        "budget_score": budget_score
    }