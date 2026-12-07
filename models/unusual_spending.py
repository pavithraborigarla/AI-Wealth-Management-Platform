from database.db import get_db_connection


def detect_unusual_spending(user_id):

    connection = get_db_connection()

    current_spending = connection.execute("""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE user_id = ?
          AND transaction_type = 'Expense'
          AND strftime('%Y-%m', transaction_date)
              = strftime('%Y-%m', 'now', 'localtime')
        GROUP BY category
    """, (user_id,)).fetchall()

    unusual_expenses = []

    for item in current_spending:

        category = item["category"]
        current_amount = float(item["total"] or 0)

        previous_spending = connection.execute("""
            SELECT AVG(monthly_total) AS average_spending
            FROM (
                SELECT SUM(amount) AS monthly_total
                FROM transactions
                WHERE user_id = ?
                  AND category = ?
                  AND transaction_type = 'Expense'
                  AND strftime('%Y-%m', transaction_date)
                      < strftime('%Y-%m', 'now', 'localtime')
                  AND transaction_date >= date('now', 'start of month', '-3 months')
                GROUP BY strftime('%Y-%m', transaction_date)
            )
        """, (user_id, category)).fetchone()

        average = float(previous_spending["average_spending"] or 0)

        if average > 0 and current_amount > average * 1.5:

            unusual_expenses.append({
                "category": category,
                "current_spending": current_amount,
                "average_spending": average,
                "increase_percentage": round(
                    ((current_amount - average) / average) * 100, 2
                )
            })

    connection.close()

    return unusual_expenses