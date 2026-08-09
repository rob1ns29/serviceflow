"""Tests fuer die Dienstleistungsverwaltung."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src import database
from src.services import add_service, get_services


class ServiceTests(unittest.TestCase):
    """Prueft das Speichern und Auslesen von Dienstleistungen."""

    def setUp(self) -> None:
        """Verwendet fuer jeden Test eine temporaere Datenbank."""
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_database_path = database.DATABASE_PATH
        database.DATABASE_PATH = (
            Path(self.temporary_directory.name) / "serviceflow.db"
        )
        database.initialize_database()

    def tearDown(self) -> None:
        """Stellt den normalen Datenbankpfad wieder her."""
        database.DATABASE_PATH = self.original_database_path
        self.temporary_directory.cleanup()

    def test_add_service_saves_service(self) -> None:
        """Eine Dienstleistung wird in der Datenbank gespeichert."""
        service_id = add_service(
            name="Rasen maehen",
            description="Rasen schneiden und Kanten nacharbeiten.",
            standard_price=45.0,
            billing_type="Festpreis",
        )

        with database.get_connection() as connection:
            service = connection.execute(
                "SELECT name, standard_price, billing_type FROM services WHERE id = ?",
                (service_id,),
            ).fetchone()

        self.assertEqual(service["name"], "Rasen maehen")
        self.assertEqual(service["standard_price"], 45.0)
        self.assertEqual(service["billing_type"], "Festpreis")

    def test_add_service_rejects_negative_price(self) -> None:
        """Ein negativer Preis wird abgelehnt."""
        with self.assertRaises(ValueError):
            add_service(
                name="Rasen maehen",
                description="",
                standard_price=-1.0,
                billing_type="Festpreis",
            )

    def test_get_services_returns_services_sorted_by_name(self) -> None:
        """Dienstleistungen werden alphabetisch sortiert ausgegeben."""
        add_service(
            name="Hecke schneiden",
            description="",
            standard_price=60.0,
            billing_type="Festpreis",
        )
        add_service(
            name="Bart schneiden",
            description="",
            standard_price=20.0,
            billing_type="Festpreis",
        )

        services = get_services()

        self.assertEqual(len(services), 2)
        self.assertEqual(services[0]["name"], "Bart schneiden")
        self.assertEqual(services[1]["name"], "Hecke schneiden")


if __name__ == "__main__":
    unittest.main()