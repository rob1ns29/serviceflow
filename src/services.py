"""Funktionen zur Verwaltung von Dienstleistungen."""

from __future__ import annotations

import sqlite3

from src.database import get_connection

BILLING_TYPES = (
    "Festpreis",
    "Stundenpreis",
    "Preis nach Fläche",
    "Individuell",
)

DATABASE_BILLING_TYPE_ALIASES = {
    "Preis nach Fläche": "Preis nach Flaeche",
}


def add_service(
    name: str,
    description: str,
    standard_price: float,
    billing_type: str,
) -> int:
    """Speichert eine neue Dienstleistung und gibt deren ID zurück."""
    cleaned_name = name.strip()
    cleaned_description = description.strip()
    cleaned_billing_type = billing_type.strip()

    if not cleaned_name:
        raise ValueError("Der Name ist ein Pflichtfeld.")

    if standard_price < 0:
        raise ValueError("Der Standardpreis darf nicht negativ sein.")

    if cleaned_billing_type not in BILLING_TYPES:
        raise ValueError("Die Abrechnungsart ist nicht gültig.")

    database_billing_type = DATABASE_BILLING_TYPE_ALIASES.get(
        cleaned_billing_type,
        cleaned_billing_type,
    )

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO services (
                    name,
                    description,
                    standard_price,
                    billing_type
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    cleaned_name,
                    cleaned_description,
                    standard_price,
                    database_billing_type,
                ),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Eine Dienstleistung mit diesem Namen existiert bereits."
        ) from error

    return int(cursor.lastrowid)


def get_services() -> list[dict[str, object]]:
    """Gibt alle Dienstleistungen alphabetisch sortiert zurück."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, name, description, standard_price, billing_type
            FROM services
            ORDER BY name
            """
        ).fetchall()

    services = [dict(row) for row in rows]

    for service in services:
        if service["billing_type"] == "Preis nach Flaeche":
            service["billing_type"] = "Preis nach Fläche"

    return services