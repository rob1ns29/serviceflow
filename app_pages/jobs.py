"""Auftragsseite der ServiceFlow-Anwendung."""

from __future__ import annotations

from datetime import time

import streamlit as st

from src.customers import get_customers
from src.jobs import (
    JOB_STATUSES,
    PAYMENT_STATUSES,
    add_job,
    delete_job,
    get_jobs,
)
from src.services import get_services

st.title("Aufträge")

customers = get_customers()
services = get_services()

if not customers or not services:
    st.warning(
        "Lege zuerst mindestens einen Kunden und eine Dienstleistung an."
    )
else:
    customer_options = {
        customer["id"]: f"{customer['first_name']} {customer['last_name']}"
        for customer in customers
    }
    service_options = {
        service["id"]: service["name"]
        for service in services
    }

    with st.form("job_form", border=True):
        st.subheader("Neuen Auftrag anlegen")

        customer_id = st.selectbox(
            "Kunde",
            options=list(customer_options),
            format_func=lambda option: customer_options[option],
        )
        service_id = st.selectbox(
            "Dienstleistung",
            options=list(service_options),
            format_func=lambda option: service_options[option],
        )
        description = st.text_area("Beschreibung")
        job_date = st.date_input("Datum")
        start_time = st.time_input("Startzeit", value=time(9, 0))
        estimated_duration_minutes = st.number_input(
            "Geschätzte Dauer in Minuten",
            min_value=15,
            value=60,
            step=15,
        )
        price = st.number_input(
            "Preis in EUR",
            min_value=0.0,
            step=1.0,
        )
        status = st.selectbox("Auftragsstatus", JOB_STATUSES)
        payment_status = st.selectbox("Zahlungsstatus", PAYMENT_STATUSES)
        amount_paid = st.number_input(
            "Bereits bezahlt in EUR",
            min_value=0.0,
            step=1.0,
        )
        notes = st.text_area("Notizen")

        submitted = st.form_submit_button("Auftrag speichern", type="primary")

    if submitted:
        try:
            add_job(
                customer_id=customer_id,
                service_id=service_id,
                description=description,
                job_date=job_date.isoformat(),
                start_time=start_time.strftime("%H:%M"),
                estimated_duration_minutes=estimated_duration_minutes,
                price=price,
                status=status,
                payment_status=payment_status,
                amount_paid=amount_paid,
                notes=notes,
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Auftrag wurde gespeichert.")

st.subheader("Auftrag löschen")

all_jobs = get_jobs()

if all_jobs:
    job_options = {
        job["id"]: (
            f"{job['job_date']} - {job['customer_name']} - {job['service_name']}"
        )
        for job in all_jobs
    }

    with st.form("delete_job_form", border=True):
        job_id = st.selectbox(
            "Auftrag auswählen",
            options=list(job_options),
            format_func=lambda option: job_options[option],
        )
        deletion_confirmed = st.checkbox(
            "Ich bestätige, dass dieser Auftrag gelöscht werden soll."
        )
        delete_submitted = st.form_submit_button(
            "Auftrag löschen",
            type="secondary",
        )

    if delete_submitted:
        if not deletion_confirmed:
            st.warning("Bestätige die Löschung mit dem Kontrollkästchen.")
        else:
            try:
                delete_job(job_id)
            except ValueError as error:
                st.error(str(error))
            else:
                st.success("Auftrag wurde gelöscht.")
else:
    st.caption("Noch keine Aufträge zum Löschen vorhanden.")

st.subheader("Auftragsübersicht")

status_filter = st.selectbox(
    "Nach Status filtern",
    options=("Alle",) + JOB_STATUSES,
)

jobs = get_jobs("" if status_filter == "Alle" else status_filter)

if jobs:
    job_rows = [
        {
            "Datum": job["job_date"],
            "Startzeit": job["start_time"] or "-",
            "Kunde": job["customer_name"],
            "Dienstleistung": job["service_name"],
            "Preis": f"{job['price']:.2f} EUR",
            "Bezahlt": f"{job['amount_paid']:.2f} EUR",
            "Status": job["status"],
            "Zahlungsstatus": job["payment_status"],
        }
        for job in jobs
    ]
    st.dataframe(job_rows, hide_index=True)
else:
    st.info("Keine passenden Aufträge gefunden.")