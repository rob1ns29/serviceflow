"""Auswertungen fuer das ServiceFlow-Dashboard."""

from __future__ import annotations

from datetime import date

from src.database import get_connection

OPEN_JOB_STATUSES = (
    "Anfrage",
    "Geplant",
    "In Bearbeitung",
)


def get_dashboard_metrics(
    reference_date: date | None = None,
) -> dict[str, int | float]:
    """Berechnet die wichtigsten Kennzahlen fuer den aktuellen Monat."""
    current_date = reference_date or date.today()
    month_prefix = current_date.strftime("%Y-%m") + "%"

    with get_connection() as connection:
        customer_count = connection.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        open_job_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM jobs
            WHERE status IN (?, ?, ?)
            """,
            OPEN_JOB_STATUSES,
        ).fetchone()[0]

        completed_job_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM jobs
            WHERE status = 'Erledigt'
            """
        ).fetchone()[0]

        unpaid_amount = connection.execute(
            """
            SELECT COALESCE(SUM(price - amount_paid), 0)
            FROM jobs
            WHERE status != 'Storniert'
            """
        ).fetchone()[0]

        job_revenue = connection.execute(
            """
            SELECT COALESCE(SUM(amount_paid), 0)
            FROM jobs
            WHERE job_date LIKE ?
              AND status != 'Storniert'
            """,
            (month_prefix,),
        ).fetchone()[0]

        additional_income = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM additional_income
            WHERE income_date LIKE ?
            """,
            (month_prefix,),
        ).fetchone()[0]

        monthly_expenses = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE expense_date LIKE ?
            """,
            (month_prefix,),
        ).fetchone()[0]

    monthly_revenue = float(job_revenue) + float(additional_income)
    monthly_expenses = float(monthly_expenses)

    return {
        "customer_count": int(customer_count),
        "open_job_count": int(open_job_count),
        "completed_job_count": int(completed_job_count),
        "unpaid_amount": float(unpaid_amount),
        "monthly_revenue": monthly_revenue,
        "monthly_expenses": monthly_expenses,
        "monthly_profit": monthly_revenue - monthly_expenses,
    }


def get_monthly_financial_overview() -> list[dict[str, str | float]]:
    """Gibt Umsatz, Kosten und Gewinn nach Monat zurueck."""
    monthly_values: dict[str, dict[str, float]] = {}

    with get_connection() as connection:
        job_revenue_rows = connection.execute(
            """
            SELECT strftime('%Y-%m', job_date) AS month, SUM(amount_paid) AS amount
            FROM jobs
            WHERE status != 'Storniert'
            GROUP BY month
            """
        ).fetchall()

        additional_income_rows = connection.execute(
            """
            SELECT strftime('%Y-%m', income_date) AS month, SUM(amount) AS amount
            FROM additional_income
            GROUP BY month
            """
        ).fetchall()

        expense_rows = connection.execute(
            """
            SELECT strftime('%Y-%m', expense_date) AS month, SUM(amount) AS amount
            FROM expenses
            GROUP BY month
            """
        ).fetchall()

    for row in job_revenue_rows:
        monthly_values.setdefault(
            row["month"],
            {"revenue": 0.0, "expenses": 0.0},
        )
        monthly_values[row["month"]]["revenue"] += float(row["amount"])

    for row in additional_income_rows:
        monthly_values.setdefault(
            row["month"],
            {"revenue": 0.0, "expenses": 0.0},
        )
        monthly_values[row["month"]]["revenue"] += float(row["amount"])

    for row in expense_rows:
        monthly_values.setdefault(
            row["month"],
            {"revenue": 0.0, "expenses": 0.0},
        )
        monthly_values[row["month"]]["expenses"] += float(row["amount"])

    return [
        {
            "month": month,
            "revenue": values["revenue"],
            "expenses": values["expenses"],
            "profit": values["revenue"] - values["expenses"],
        }
        for month, values in sorted(monthly_values.items())
    ]