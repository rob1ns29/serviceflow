"""Tests für die Auftragsverwaltung."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src import database
from src.customers import add_customer
from src.jobs import add_job, delete_job, get_jobs, update_job
from src.services import add_service


class JobTests(unittest.TestCase):
    """Prüft das Speichern, Bearbeiten, Auslesen und Löschen von Aufträgen."""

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

    def test_add_job_saves_job(self) -> None:
        """Ein Auftrag wird mit seinen wichtigsten Daten gespeichert."""
        job_id = add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            start_time="09:00",
            estimated_duration_minutes=60,
            price=45.0,
            status="Geplant",
            payment_status="Offen",
        )

        with database.get_connection() as connection:
            job = connection.execute(
                """
                SELECT customer_id, service_id, price, status, payment_status
                FROM jobs
                WHERE id = ?
                """,
                (job_id,),
            ).fetchone()

        self.assertEqual(job["customer_id"], self.customer_id)
        self.assertEqual(job["service_id"], self.service_id)
        self.assertEqual(job["price"], 45.0)
        self.assertEqual(job["status"], "Geplant")
        self.assertEqual(job["payment_status"], "Offen")

    def test_update_job_changes_job_details(self) -> None:
        """Die Bearbeitung speichert geänderte Auftragsdaten."""
        job_id = add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=45.0,
            status="Geplant",
            payment_status="Offen",
        )

        update_job(
            job_id=job_id,
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-11",
            start_time="10:00",
            estimated_duration_minutes=90,
            price=60.0,
            status="In Bearbeitung",
            payment_status="Teilweise bezahlt",
            amount_paid=20.0,
            description="Zusätzliche Gartenpflege",
            notes="Bitte am Tor klingeln.",
        )

        job = get_jobs("In Bearbeitung")[0]

        self.assertEqual(job["job_date"], "2026-08-11")
        self.assertEqual(job["price"], 60.0)
        self.assertEqual(job["amount_paid"], 20.0)
        self.assertEqual(job["description"], "Zusätzliche Gartenpflege")

    def test_get_jobs_filters_and_includes_names(self) -> None:
        """Aufträge enthalten Kunden- und Dienstleistungsnamen."""
        add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=45.0,
            status="Erledigt",
            payment_status="Bezahlt",
            amount_paid=45.0,
        )

        jobs = get_jobs("Erledigt")

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["customer_name"], "Max Mustermann")
        self.assertEqual(jobs[0]["service_name"], "Rasen mähen")
        self.assertEqual(jobs[0]["payment_status"], "Bezahlt")

    def test_delete_job_removes_job(self) -> None:
        """Ein Auftrag wird gelöscht."""
        job_id = add_job(
            customer_id=self.customer_id,
            service_id=self.service_id,
            job_date="2026-08-10",
            price=45.0,
            status="Geplant",
            payment_status="Offen",
        )

        delete_job(job_id)

        self.assertEqual(get_jobs(), [])

    def test_add_job_requires_full_payment_for_paid_status(self) -> None:
        """Ein bezahlter Auftrag braucht den vollständigen Betrag."""
        with self.assertRaises(ValueError):
            add_job(
                customer_id=self.customer_id,
                service_id=self.service_id,
                job_date="2026-08-10",
                price=45.0,
                status="Erledigt",
                payment_status="Bezahlt",
                amount_paid=0.0,
            )


if __name__ == "__main__":
    unittest.main()