"""Funktionen zur Verwaltung von Aufträgen."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime

from src.database import get_connection

JOB_STATUSES = (
    "Anfrage",
    "Geplant",
    "In Bearbeitung",
    "Erledigt",
    "Storniert",
)

PAYMENT_STATUSES = (
    "Offen",
    "Teilweise bezahlt",
    "Bezahlt",
)


def _validate_job_data(
    customer_id: int,
    service_id: int,
    job_date: str,
    price: float,
    status: str,
    payment_status: str,
    start_time: str,
    estimated_duration_minutes: int | None,
    amount_paid: float,
) -> tuple[str, str, str, str]:
    """Prüft Auftragsdaten und gibt bereinigte Werte zurück."""
    cleaned_status = status.strip()
    cleaned_payment_status = payment_status.strip()
    cleaned_job_date = job_date.strip()
    cleaned_start_time = start_time.strip()

    if customer_id <= 0:
        raise ValueError("Ein gültiger Kunde muss ausgewählt werden.")

    if service_id <= 0:
        raise ValueError("Eine gültige Dienstleistung muss ausgewählt werden.")

    try:
        date.fromisoformat(cleaned_job_date)
    except ValueError as error:
        raise ValueError("Das Datum muss im Format JJJJ-MM-TT vorliegen.") from error

    if cleaned_start_time:
        try:
            datetime.strptime(cleaned_start_time, "%H:%M")
        except ValueError as error:
            raise ValueError("Die Startzeit muss im Format HH:MM vorliegen.") from error

    if estimated_duration_minutes is not None and estimated_duration_minutes <= 0:
        raise ValueError("Die geschätzte Dauer muss größer als null sein.")

    if price < 0:
        raise ValueError("Der Preis darf nicht negativ sein.")

    if amount_paid < 0 or amount_paid > price:
        raise ValueError("Der bezahlte Betrag muss zwischen null und dem Preis liegen.")

    if cleaned_status not in JOB_STATUSES:
        raise ValueError("Der Auftragsstatus ist nicht gültig.")

    if cleaned_payment_status not in PAYMENT_STATUSES:
        raise ValueError("Der Zahlungsstatus ist nicht gültig.")

    if cleaned_payment_status == "Offen" and amount_paid != 0:
        raise ValueError("Bei offenem Zahlungsstatus muss der bezahlte Betrag null sein.")

    if cleaned_payment_status == "Teilweise bezahlt":
        if amount_paid <= 0 or amount_paid >= price:
            raise ValueError(
                "Bei Teilzahlung muss ein Betrag zwischen null und dem Preis angegeben werden."
            )

    if cleaned_payment_status == "Bezahlt" and amount_paid != price:
        raise ValueError("Bei bezahltem Auftrag muss der volle Preis erfasst werden.")

    return (
        cleaned_status,
        cleaned_payment_status,
        cleaned_job_date,
        cleaned_start_time,
    )


def add_job(
    customer_id: int,
    service_id: int,
    job_date: str,
    price: float,
    status: str,
    payment_status: str,
    description: str = "",
    start_time: str = "",
    estimated_duration_minutes: int | None = None,
    notes: str = "",
    amount_paid: float = 0.0,
) -> int:
    """Speichert einen Auftrag und gibt dessen ID zurück."""
    (
        cleaned_status,
        cleaned_payment_status,
        cleaned_job_date,
        cleaned_start_time,
    ) = _validate_job_data(
        customer_id,
        service_id,
        job_date,
        price,
        status,
        payment_status,
        start_time,
        estimated_duration_minutes,
        amount_paid,
    )

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO jobs (
                    customer_id,
                    service_id,
                    description,
                    job_date,
                    start_time,
                    estimated_duration_minutes,
                    price,
                    amount_paid,
                    status,
                    payment_status,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    service_id,
                    description.strip(),
                    cleaned_job_date,
                    cleaned_start_time or None,
                    estimated_duration_minutes,
                    price,
                    amount_paid,
                    cleaned_status,
                    cleaned_payment_status,
                    notes.strip(),
                ),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Der ausgewählte Kunde oder die Dienstleistung existiert nicht."
        ) from error

    return int(cursor.lastrowid)


def get_jobs(status: str = "") -> list[dict[str, object]]:
    """Gibt Aufträge mit Kunden- und Dienstleistungsnamen zurück."""
    cleaned_status = status.strip()

    if cleaned_status and cleaned_status not in JOB_STATUSES:
        raise ValueError("Der Auftragsstatus ist nicht gültig.")

    query = """
        SELECT
            jobs.id,
            jobs.customer_id,
            jobs.service_id,
            jobs.description,
            jobs.job_date,
            jobs.start_time,
            jobs.estimated_duration_minutes,
            jobs.price,
            jobs.amount_paid,
            jobs.status,
            jobs.payment_status,
            jobs.notes,
            customers.first_name || ' ' || customers.last_name AS customer_name,
            services.name AS service_name
        FROM jobs
        JOIN customers ON customers.id = jobs.customer_id
        JOIN services ON services.id = jobs.service_id
    """
    parameters: tuple[str, ...] = ()

    if cleaned_status:
        query += " WHERE jobs.status = ?"
        parameters = (cleaned_status,)

    query += " ORDER BY jobs.job_date DESC, jobs.start_time ASC"

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [dict(row) for row in rows]


def update_job(
    job_id: int,
    customer_id: int,
    service_id: int,
    job_date: str,
    price: float,
    status: str,
    payment_status: str,
    description: str = "",
    start_time: str = "",
    estimated_duration_minutes: int | None = None,
    notes: str = "",
    amount_paid: float = 0.0,
) -> None:
    """Aktualisiert die Daten eines vorhandenen Auftrags."""
    if job_id <= 0:
        raise ValueError("Der Auftrag ist nicht gültig.")

    (
        cleaned_status,
        cleaned_payment_status,
        cleaned_job_date,
        cleaned_start_time,
    ) = _validate_job_data(
        customer_id,
        service_id,
        job_date,
        price,
        status,
        payment_status,
        start_time,
        estimated_duration_minutes,
        amount_paid,
    )

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                UPDATE jobs
                SET
                    customer_id = ?,
                    service_id = ?,
                    description = ?,
                    job_date = ?,
                    start_time = ?,
                    estimated_duration_minutes = ?,
                    price = ?,
                    amount_paid = ?,
                    status = ?,
                    payment_status = ?,
                    notes = ?
                WHERE id = ?
                """,
                (
                    customer_id,
                    service_id,
                    description.strip(),
                    cleaned_job_date,
                    cleaned_start_time or None,
                    estimated_duration_minutes,
                    price,
                    amount_paid,
                    cleaned_status,
                    cleaned_payment_status,
                    notes.strip(),
                    job_id,
                ),
            )
    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Der ausgewählte Kunde oder die Dienstleistung existiert nicht."
        ) from error

    if cursor.rowcount == 0:
        raise ValueError("Der Auftrag wurde nicht gefunden.")


def delete_job(job_id: int) -> None:
    """Löscht einen Auftrag."""
    if job_id <= 0:
        raise ValueError("Der Auftrag ist nicht gültig.")

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM jobs WHERE id = ?",
            (job_id,),
        )

    if cursor.rowcount == 0:
        raise ValueError("Der Auftrag wurde nicht gefunden.")