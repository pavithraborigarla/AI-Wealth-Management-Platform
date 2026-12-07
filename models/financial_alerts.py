from database.db import get_db_connection
"""Budget alert generation and persistence."""


class Alerts:
    """Generate and store budget alerts for a user."""

    def __init__(self, connection_factory=get_db_connection):
        self.connection_factory = connection_factory

    def generate_budget_alerts(self, user_id):
        connection = self.connection_factory()
        try:
            budgets = connection.execute(
                "SELECT category, monthly_limit FROM budgets WHERE user_id = ?",
                (user_id,),
            ).fetchall()
            alerts = []

            for budget in budgets:
                category = budget["category"]
                monthly_limit = float(budget["monthly_limit"] or 0)
                result = connection.execute(
                    """SELECT COALESCE(SUM(amount), 0) AS total_spent
                       FROM transactions
                       WHERE user_id = ? AND category = ?
                         AND transaction_type = 'Expense'
                         AND strftime('%Y-%m', transaction_date)
                             = strftime('%Y-%m', 'now', 'localtime')""",
                    (user_id, category),
                ).fetchone()
                spent = float(result["total_spent"] or 0)
                percentage = spent / monthly_limit * 100 if monthly_limit > 0 else 0

                if percentage >= 100:
                    alert = (
                        "Budget Exceeded",
                        f"You exceeded your {category} budget. "
                        f"Spent ₹{spent:.2f} out of ₹{monthly_limit:.2f}.",
                    )
                elif percentage >= 80:
                    alert = (
                        "Budget Warning",
                        f"You have used {percentage:.1f}% of your {category} "
                        "budget. Please control your spending.",
                    )
                else:
                    continue

                alerts.append(alert)
                alert_type, message = alert
                existing = connection.execute(
                    """SELECT id FROM alerts
                       WHERE user_id = ? AND alert_type = ? AND message = ?
                         AND date(created_at) = date('now', 'localtime')""",
                    (user_id, alert_type, message),
                ).fetchone()
                if not existing:
                    connection.execute(
                        "INSERT INTO alerts (user_id, alert_type, message) VALUES (?, ?, ?)",
                        (user_id, alert_type, message),
                    )

            connection.commit()
            return alerts
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def generate_budget_alerts(user_id):
    """Compatibility wrapper for generating a user's budget alerts."""
    return Alerts().generate_budget_alerts(user_id)