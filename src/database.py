"""Hilfsfunktionen fuer die lokale SQLite-Datenbank."""

from __future__ import annotations

import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "serviceflow.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    address TEXT,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    standard_price REAL NOT NULL CHECK (standard_price >= 0),
    billing_type TEXT NOT NULL CHECK (
        billing_type IN (
            'Festpreis',
            'Stundenpreis',
            'Preis nach Flaeche',
            'Individuell'
        )
    ),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL,
    description TEXT,
    job_date TEXT NOT NULL,
    start_time TEXT,
    estimated_duration_minutes INTEGER CHECK (estimated_duration_minutes > 0),
    price REAL NOT NULL CHECK (price >= 0),
    amount_paid REAL NOT NULL DEFAULT 0 CHECK (
        amount_paid >= 0 AND amount_paid <= price
    ),
    status TEXT NOT NULL CHECK (
        status IN (
            'Anfrage',
            'Geplant',
            'In Bearbeitung',
            'Erledigt',
            'Storniert'
        )
    ),
    payment_status TEXT NOT NULL CHECK (
        payment_status IN (
            'Offen',
            'Teilweise bezahlt',
            'Bezahlt'
        )
    ),
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    category TEXT NOT NULL CHECK (
        category IN (
            'Material',
            'Fahrtkosten',
            'Werkzeuge',
            'Werbung',
            'Sonstiges'
        )
    ),
    amount REAL NOT NULL CHECK (amount >= 0),
    expense_date TEXT NOT NULL,
    job_id INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS additional_income (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 0),
    income_date TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection() -> sqlite3.Connection:
    """Stellt eine Verbindung zur lokalen SQLite-Datenbank her."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database() -> None:
    """Erstellt alle Datenbanktabellen, falls sie noch nicht existieren."""
    with get_connection() as connection:
        connection.executescript(SCHEMA)