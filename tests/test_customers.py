"""Tests für die Kundenverwaltung."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src import database
from src.customers import (
    add_customer,
    delete_customer,
    get_customers,
    update_customer,
)


class CustomerTests(unittest.TestCase):
    """Prüft das Speichern, Suchen, Bearbeiten und Löschen von Kunden."""

    def setUp(self) -> None:
        """Verwendet für jeden Test eine temporäre Datenbank."""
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

    def test_add_customer_saves_customer(self) -> None:
        """Ein vollständiger Kunde wird in der Datenbank gespeichert."""
        customer_id = add_customer(
            first_name="Max",
            last_name="Mustermann",
            phone="0123456789",
            email="max@example.com",
        )

        with database.get_connection() as connection:
            customer = connection.execute(
                "SELECT first_name, last_name, email FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()

        self.assertEqual(customer["first_name"], "Max")
        self.assertEqual(customer["last_name"], "Mustermann")
        self.assertEqual(customer["email"], "max@example.com")

    def test_add_customer_requires_first_name(self) -> None:
        """Ein Kunde ohne Vorname wird abgelehnt."""
        with self.assertRaises(ValueError):
            add_customer(first_name="", last_name="Mustermann")

    def test_get_customers_filters_results(self) -> None:
        """Die Suche liefert nur passende Kunden zurück."""
        add_customer(
            first_name="Max",
            last_name="Mustermann",
            email="max@example.com",
        )
        add_customer(
            first_name="Erika",
            last_name="Musterfrau",
            email="erika@example.com",
        )

        customers = get_customers("max@example.com")

        self.assertEqual(len(customers), 1)
        self.assertEqual(customers[0]["first_name"], "Max")

    def test_update_customer_changes_customer_details(self) -> None:
        """Die Bearbeitung speichert die geänderten Kundendaten."""
        customer_id = add_customer(
            first_name="Max",
            last_name="Mustermann",
            email="max@example.com",
        )

        update_customer(
            customer_id=customer_id,
            first_name="Maximilian",
            last_name="Mustermann",
            phone="0123456789",
            email="maximilian@example.com",
            address="Musterstraße 1",
            notes="Stammkunde",
        )

        customer = get_customers("maximilian@example.com")[0]

        self.assertEqual(customer["first_name"], "Maximilian")
        self.assertEqual(customer["phone"], "0123456789")
        self.assertEqual(customer["address"], "Musterstraße 1")

    def test_delete_customer_removes_customer(self) -> None:
        """Ein Kunde ohne Aufträge wird gelöscht."""
        customer_id = add_customer(
            first_name="Max",
            last_name="Mustermann",
        )

        delete_customer(customer_id)

        self.assertEqual(get_customers(), [])


if __name__ == "__main__":
    unittest.main()