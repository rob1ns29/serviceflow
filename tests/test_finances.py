"""Tests fuer die Finanzverwaltung."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src import database
from src.finances import (
    add_additional_income,
    add_expense,
    get_additional_incomes,
    get_expenses,
)


class FinanceTests(unittest.TestCase):
    """Prueft das Speichern, Auslesen und Validieren von Finanzdaten."""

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

    def test_get_expenses_returns_saved_expense(self) -> None:
        """Eine gespeicherte Ausgabe erscheint in der Kostenuebersicht."""
        add_expense(
            description="Benzin",
            category="Fahrtkosten",
            amount=35.5,
            expense_date="2026-08-10",
        )

        expenses = get_expenses()

        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["description"], "Benzin")
        self.assertEqual(expenses[0]["category"], "Fahrtkosten")
        self.assertEqual(expenses[0]["amount"], 35.5)

    def test_get_additional_incomes_returns_saved_income(self) -> None:
        """Eine Einnahme erscheint in der Einnahmenuebersicht."""
        add_additional_income(
            description="Verkauf von Material",
            amount=20.0,
            income_date="2026-08-10",
        )

        incomes = get_additional_incomes()

        self.assertEqual(len(incomes), 1)
        self.assertEqual(incomes[0]["description"], "Verkauf von Material")
        self.assertEqual(incomes[0]["amount"], 20.0)

    def test_add_expense_rejects_negative_amount(self) -> None:
        """Ein negativer Kostenbetrag wird abgelehnt."""
        with self.assertRaises(ValueError):
            add_expense(
                description="Benzin",
                category="Fahrtkosten",
                amount=-1.0,
                expense_date="2026-08-10",
            )


if __name__ == "__main__":
    unittest.main()