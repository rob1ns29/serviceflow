"""Funktionen zur Verwaltung von Kunden."""

from __future__ import annotations

import sqlite3

from src.database import get_connection


def _clean_customer_details(
    first_name: str,
    last_name: str,
    phone: str,
    email: str,
    address: str,
    notes: str,
) -> tuple[str, str, str, str, str, str]:
    """Prüft und bereinigt Kundendaten."""
    cleaned_first_name = first_name.strip()
    cleaned_last_name = last_name.strip()

    if not cleaned_first_name:
        raise ValueError("Der Vorname ist ein Pflichtfeld.")

    if not cleaned_last_name:
        raise ValueError("Der Nachname ist ein Pflichtfeld.")

    return (
        cleaned_first_name,
        cleaned_last_name,
        phone.strip(),
        email.strip(),
        address.strip(),
        notes.strip(),
    )


def add_customer(
    first_name: str,
    last_name: str,
    phone: str = "",
    email: str = "",
    address: str = "",
    notes: str = "",
) -> int:
    """Speichert einen neuen Kunden und gibt dessen ID zurück."""
    customer_details = _clean_customer_details(
        first_name,
        last_name,
        phone,
        email,
        address,
        notes,
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO customers (
                first_name,
                last_name,
                phone,
                email,
                address,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            customer_details,
        )

    return int(cursor.lastrowid)


def get_customers(search_term: str = "") -> list[dict[str, object]]:
    """Gibt Kunden alphabetisch sortiert zurück."""
    cleaned_search_term = search_term.strip()

    query = """
        SELECT id, first_name, last_name, phone, email, address, notes
        FROM customers
    """
    parameters: tuple[str, ...] = ()

    if cleaned_search_term:
        search_pattern = f"%{cleaned_search_term}%"
        query += """
            WHERE first_name LIKE ?
               OR last_name LIKE ?
               OR phone LIKE ?
               OR email LIKE ?
        """
        parameters = (search_pattern,) * 4

    query += " ORDER BY last_name, first_name"

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [dict(row) for row in rows]


def update_customer(
    customer_id: int,
    first_name: str,
    last_name: str,
    phone: str = "",
    email: str = "",
    address: str = "",
    notes: str = "",
) -> None:
    """Aktualisiert die Daten eines vorhandenen Kunden."""
    if customer_id <= 0:
        raise ValueError("Der Kunde ist nicht gültig.")

    customer_details = _clean_customer_details(
        first_name,
        last_name,
        phone,
        email,
        address,
        notes,
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE customers
            SET
                first_name = ?,
                last_name = ?,
                phone = ?,
                email = ?,
                address = ?,
                notes = ?
            WHERE id = ?
            """,
            (*customer_details, customer_id),
        )

    if cursor.rowcount == 0:
        raise ValueError("Der Kunde wurde nicht gefunden.")


def delete_customer(customer_id: int) -> None:
    """Löscht einen Kunden ohne zugehörige Aufträge."""
    if customer_id <= 0:
        raise ValueError("Der Kunde ist nicht gültig.")

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                "DELETE FROM customers WHERE id = ?",
                (customer_id,),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Der Kunde kann nicht gelöscht werden, weil Aufträge vorhanden sind."
        ) from error

    if cursor.rowcount == 0:
        raise ValueError("Der Kunde wurde nicht gefunden.")