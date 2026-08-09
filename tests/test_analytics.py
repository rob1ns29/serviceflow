"""Tests für die Dashboard-Auswertungen."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from src import database
from src.analytics import (
    get_dashboard_metrics,
    get_job_counts_by_status,
    get_monthly_financial_overview,
    get_revenue_by_service,
    get_top_customers,
)
from src.customers import add_customer
from src.finances import add_additional_income, add_expense
from src.jobs import add_job
from src.services import add_service


class AnalyticsTests(unittest.TestCase):
    """Prüft die wichtigsten Kennzahlen und Auswertungen."""

    def setUp(self) -> None:
        """Verwendet für jeden Test eine temporäre Datenbank."""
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
            name="Rasen mähen",
            description="",
            standard_price=45.0,
            billing_type="Festpreis",
        )

    def tearDown(self) -> None:
        """Stellt den normalen Datenbankpfad wieder her."""
        database.DATABASE_PATH = self.original_database_path
        self.temporary_directory.cleanup()

    def test_get_dashboard_metrics_calculates_monthly_values(self) -> None:
        """Das Dashboard berechnet Kennzahlen aus Kunden, Aufträgen und Finanzen."""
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
        """Die Übersicht fasst Umsatz, Kosten und Gewinn je Monat zusammen."""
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

    def test_get_revenue_by_service_returns_paid_revenue(self) -> None:
        """Die Auswertung enthält bezahlten Umsatz je Dienstleistung."""
        add_service(
            name="Hecke schneiden",
            description="",
            standard_price=60.0,
            billing_type="Festpreis",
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

        revenue_by_service = get_revenue_by_service()

        self.assertEqual(revenue_by_service[0]["service_name"], "Rasen mähen")
        self.assertEqual(revenue_by_service[0]["revenue"], 45.0)
        self.assertEqual(revenue_by_service[1]["service_name"], "Hecke schneiden")
        self.assertEqual(revenue_by_service[1]["revenue"], 0)

def test_get_job_counts_by_status_counts_each_status(self) -> None:
        """Die Auswertung zählt Aufträge für jeden vorhandenen Status."""
        for _ in range(2):
            add_job(
                customer_id=self.customer_id,
                service_id=self.service_id,
                job_date="2026-08-10",
                price=45.0,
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

        status_counts = get_job_counts_by_status()

        self.assertEqual(status_counts[0]["status"], "Geplant")
        self.assertEqual(status_counts[0]["job_count"], 2)
        self.assertEqual(status_counts[1]["status"], "Erledigt")
        self.assertEqual(status_counts[1]["job_count"], 1)

def test_get_top_customers_orders_customers_by_revenue(self) -> None:
        """Die Auswertung sortiert Kunden nach ihrem bezahlten Umsatz."""
        second_customer_id = add_customer(
            first_name="Erika",
            last_name="Musterfrau",
        )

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
            customer_id=second_customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=50.0,
            status="Erledigt",
            payment_status="Bezahlt",
            amount_paid=50.0,
        )

        top_customers = get_top_customers()

        self.assertEqual(top_customers[0]["customer_name"], "Max Mustermann")
        self.assertEqual(top_customers[0]["revenue"], 100.0)
        self.assertEqual(top_customers[1]["customer_name"], "Erika Musterfrau")
        self.assertEqual(top_customers[1]["revenue"], 50.0)

if __name__ == "__main__":
    unittest.main()