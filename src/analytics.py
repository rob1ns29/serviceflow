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
def get_revenue_by_service() -> list[dict[str, object]]:
    """Gibt den bezahlten Umsatz je Dienstleistung zurück."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                services.name AS service_name,
                COALESCE(SUM(jobs.amount_paid), 0) AS revenue
            FROM services
            LEFT JOIN jobs
                ON jobs.service_id = services.id
                AND jobs.status != 'Storniert'
            GROUP BY services.id, services.name
            ORDER BY revenue DESC, services.name
            """
        ).fetchall()

    return [dict(row) for row in rows]

def get_job_counts_by_status() -> list[dict[str, object]]:
    """Gibt die Anzahl der Aufträge je Status zurück."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT status, COUNT(*) AS job_count
            FROM jobs
            GROUP BY status
            ORDER BY job_count DESC, status
            """
        ).fetchall()

    return [dict(row) for row in rows]

def get_top_customers(limit: int = 5) -> list[dict[str, object]]:
    """Gibt die Kunden mit dem höchsten bezahlten Umsatz zurück."""
    if limit <= 0:
        raise ValueError("Die Anzahl der Kunden muss größer als null sein.")

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                customers.first_name || ' ' || customers.last_name AS customer_name,
                COUNT(jobs.id) AS job_count,
                SUM(jobs.amount_paid) AS revenue
            FROM customers
            JOIN jobs ON jobs.customer_id = customers.id
            WHERE jobs.status != 'Storniert'
            GROUP BY customers.id, customers.first_name, customers.last_name
            HAVING revenue > 0
            ORDER BY revenue DESC, customer_name
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]