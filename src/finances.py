"""Funktionen zur Verwaltung von Einnahmen und Kosten."""

from __future__ import annotations

import sqlite3
from datetime import date

from src.database import get_connection

EXPENSE_CATEGORIES = (
    "Material",
    "Fahrtkosten",
    "Werkzeuge",
    "Werbung",
    "Sonstiges",
)


def add_expense(
    description: str,
    category: str,
    amount: float,
    expense_date: str,
    job_id: int | None = None,
) -> int:
    """Speichert eine Ausgabe und gibt deren ID zurueck."""
    cleaned_description = description.strip()
    cleaned_category = category.strip()
    cleaned_expense_date = expense_date.strip()

    if not cleaned_description:
        raise ValueError("Die Beschreibung ist ein Pflichtfeld.")

    if cleaned_category not in EXPENSE_CATEGORIES:
        raise ValueError("Die Kostenkategorie ist nicht gueltig.")

    if amount < 0:
        raise ValueError("Der Betrag darf nicht negativ sein.")

    try:
        date.fromisoformat(cleaned_expense_date)
    except ValueError as error:
        raise ValueError("Das Datum muss im Format JJJJ-MM-TT vorliegen.") from error

    if job_id is not None and job_id <= 0:
        raise ValueError("Der zugehoerige Auftrag ist nicht gueltig.")

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO expenses (
                    description,
                    category,
                    amount,
                    expense_date,
                    job_id
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    cleaned_description,
                    cleaned_category,
                    amount,
                    cleaned_expense_date,
                    job_id,
                ),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("Der zugehoerige Auftrag existiert nicht.") from error

    return int(cursor.lastrowid)


def add_additional_income(
    description: str,
    amount: float,
    income_date: str,
) -> int:
    """Speichert eine zusaetzliche Einnahme und gibt deren ID zurueck."""
    cleaned_description = description.strip()
    cleaned_income_date = income_date.strip()

    if not cleaned_description:
        raise ValueError("Die Beschreibung ist ein Pflichtfeld.")

    if amount < 0:
        raise ValueError("Der Betrag darf nicht negativ sein.")

    try:
        date.fromisoformat(cleaned_income_date)
    except ValueError as error:
        raise ValueError("Das Datum muss im Format JJJJ-MM-TT vorliegen.") from error

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO additional_income (
                description,
                amount,
                income_date
            )
            VALUES (?, ?, ?)
            """,
            (
                cleaned_description,
                amount,
                cleaned_income_date,
            ),
        )

    return int(cursor.lastrowid)


def get_expenses() -> list[dict[str, object]]:
    """Gibt Kosten absteigend nach Datum zurueck."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, description, category, amount, expense_date, job_id
            FROM expenses
            ORDER BY expense_date DESC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_additional_incomes() -> list[dict[str, object]]:
    """Gibt zusaetzliche Einnahmen absteigend nach Datum zurueck."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, description, amount, income_date
            FROM additional_income
            ORDER BY income_date DESC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]