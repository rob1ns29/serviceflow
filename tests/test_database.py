"""Tests fuer die Datenbankinitialisierung."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src import database

EXPECTED_TABLES = {
    "customers",
    "services",
    "jobs",
    "expenses",
    "additional_income",
}


class DatabaseInitializationTests(unittest.TestCase):
    """Prueft, ob alle benoetigten Tabellen erstellt werden."""

    def setUp(self) -> None:
        """Verwendet fuer jeden Test eine temporaere Datenbankdatei."""
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_database_path = database.DATABASE_PATH
        database.DATABASE_PATH = (
            Path(self.temporary_directory.name) / "serviceflow.db"
        )

    def tearDown(self) -> None:
        """Stellt den normalen Datenbankpfad wieder her."""
        database.DATABASE_PATH = self.original_database_path
        self.temporary_directory.cleanup()

    def test_initialize_database_creates_expected_tables(self) -> None:
        """Die Initialisierung legt alle Grundtabellen an."""
        database.initialize_database()

        with database.get_connection() as connection:
            rows = connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()

        table_names = {row["name"] for row in rows}

        self.assertTrue(EXPECTED_TABLES.issubset(table_names))


if __name__ == "__main__":
    unittest.main()