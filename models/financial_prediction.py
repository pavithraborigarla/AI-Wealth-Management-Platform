from datetime import date
from database.db import get_db_connection


def predict_future_finances(user_id):

    connection = get_db_connection()

    try:
        today = date.today()

        # Get the current month and previous five months
        months = []

        year = today.year
        month = today.month

        for _ in range(6):
            months.append(f"{year}-{month:02d}")

            month -= 1

            if month == 0:
                month = 12
                year -= 1

        months.reverse()

        # Get monthly income and expenses
        monthly_data = connection.execute("""
            SELECT
                strftime('%Y-%m', transaction_date) AS month,

                SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END) AS income,

                SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END) AS expenses

            FROM transactions

            WHERE user_id = ?
            AND strftime('%Y-%m', transaction_date) >= ?
            AND strftime('%Y-%m', transaction_date) <= ?

            GROUP BY strftime('%Y-%m', transaction_date)

        """, (
            user_id,
            months[0],
            months[-1]
        )).fetchall()

        # Prepare six months of data, including months without transactions
        monthly_totals = {
            m: {"income": 0, "expenses": 0}
            for m in months
        }

        for row in monthly_data:
            monthly_totals[row["month"]] = {
                "income": row["income"] or 0,
                "expenses": row["expenses"] or 0
            }

        average_income = sum(
            item["income"] for item in monthly_totals.values()
        ) / 6

        average_expenses = sum(
            item["expenses"] for item in monthly_totals.values()
        ) / 6

        # Calculate current all-time savings balance
        totals = connection.execute("""
            SELECT
                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Income'
                    THEN amount ELSE 0 END), 0) AS income,

                COALESCE(SUM(CASE
                    WHEN transaction_type = 'Expense'
                    THEN amount ELSE 0 END), 0) AS expenses

            FROM transactions
            WHERE user_id = ?

        """, (user_id,)).fetchone()

        current_savings = totals["income"] - totals["expenses"]

        monthly_savings = average_income - average_expenses

        # Generate six-month forecast
        predictions = []

        for i in range(1, 7):

            projected_savings = (
                current_savings + monthly_savings * i
            )

            predictions.append({
                "month": f"Month {i}",
                "income": round(average_income, 2),
                "expenses": round(average_expenses, 2),
                "savings": round(projected_savings, 2)
            })

        return {
            "average_income": round(average_income, 2),
            "average_expenses": round(average_expenses, 2),
            "monthly_savings": round(monthly_savings, 2),
            "current_savings": round(current_savings, 2),
            "predictions": predictions
        }

    finally:
        connection.close()