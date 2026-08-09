"""Tests fuer die Dashboard-Auswertungen."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from src import database
from src.analytics import (
    get_dashboard_metrics,
    get_monthly_financial_overview,
)
from src.customers import add_customer
from src.finances import add_additional_income, add_expense
from src.jobs import add_job
from src.services import add_service


class AnalyticsTests(unittest.TestCase):
    """Prueft die wichtigsten Kennzahlen des Dashboards."""

    def setUp(self) -> None:
        """Verwendet fuer jeden Test eine temporaere Datenbank."""
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_database_path = database.DATABASE_PATH
        database.DATABASE_PATH = (
            Path(self.temporary_directory.name) / "serviceflow.db"
        )
        database.initialize_database()

        self.customer_id = add_customer(
            first_name="Max",
            last_name="Mustermann",
        )
        self.service_id = add_service(
            name="Rasen maehen",
            description="",
            standard_price=45.0,
            billing_type="Festpreis",
        )

    def tearDown(self) -> None:
        """Stellt den normalen Datenbankpfad wieder her."""
        database.DATABASE_PATH = self.original_database_path
        self.temporary_directory.cleanup()

    def test_get_dashboard_metrics_calculates_monthly_values(self) -> None:
        """Das Dashboard berechnet Kennzahlen aus Kunden, Auftraegen und Finanzen."""
        add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=100.0,
            status="Geplant",
            payment_status="Offen",
        )
        add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=45.0,
            status="Erledigt",
            payment_status="Bezahlt",
            amount_paid=45.0,
        )
        add_additional_income(
            description="Materialverkauf",
            amount=20.0,
            income_date="2026-08-10",
        )
        add_expense(
            description="Benzin",
            category="Fahrtkosten",
            amount=15.0,
            expense_date="2026-08-10",
        )

        metrics = get_dashboard_metrics(reference_date=date(2026, 8, 10))

        self.assertEqual(metrics["customer_count"], 1)
        self.assertEqual(metrics["open_job_count"], 1)
        self.assertEqual(metrics["completed_job_count"], 1)
        self.assertEqual(metrics["unpaid_amount"], 100.0)
        self.assertEqual(metrics["monthly_revenue"], 65.0)
        self.assertEqual(metrics["monthly_expenses"], 15.0)
        self.assertEqual(metrics["monthly_profit"], 50.0)

    def test_get_monthly_financial_overview_groups_values_by_month(self) -> None:
        """Die Finanzübersicht fasst Umsatz, Kosten und Gewinn je Monat zusammen."""
        add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=100.0,
            status="Erledigt",
            payment_status="Bezahlt",
            amount_paid=100.0,
        )
        add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-09-10",
            price=50.0,
            status="Erledigt",
            payment_status="Bezahlt",
            amount_paid=50.0,
        )
        add_additional_income(
            description="Materialverkauf",
            amount=20.0,
            income_date="2026-08-10",
        )
        add_expense(
            description="Benzin",
            category="Fahrtkosten",
            amount=30.0,
            expense_date="2026-08-10",
        )
        add_expense(
            description="Werbung",
            category="Werbung",
            amount=10.0,
            expense_date="2026-09-10",
        )

        overview = get_monthly_financial_overview()

        self.assertEqual(len(overview), 2)
        self.assertEqual(overview[0]["month"], "2026-08")
        self.assertEqual(overview[0]["revenue"], 120.0)
        self.assertEqual(overview[0]["expenses"], 30.0)
        self.assertEqual(overview[0]["profit"], 90.0)
        self.assertEqual(overview[1]["month"], "2026-09")
        self.assertEqual(overview[1]["revenue"], 50.0)
        self.assertEqual(overview[1]["expenses"], 10.0)
        self.assertEqual(overview[1]["profit"], 40.0)


if __name__ == "__main__":
    unittest.main()