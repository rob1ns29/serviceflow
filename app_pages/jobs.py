"""Auftragsseite der ServiceFlow-Anwendung."""

from __future__ import annotations

from datetime import date, time

import streamlit as st

from src.customers import get_customers
from src.jobs import (
    JOB_STATUSES,
    PAYMENT_STATUSES,
    add_job,
    delete_job,
    get_jobs,
    update_job,
)
from src.services import get_services

st.title("Aufträge")

customers = get_customers()
services = get_services()

customer_options = {
    customer["id"]: f"{customer['first_name']} {customer['last_name']}"
    for customer in customers
}
service_options = {
    service["id"]: service["name"]
    for service in services
}

if not customers or not services:
    st.warning(
        "Lege zuerst mindestens einen Kunden und eine Dienstleistung an."
    )
else:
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

all_jobs = get_jobs()

st.subheader("Auftrag bearbeiten")

if all_jobs:
    job_options = {
        job["id"]: (
            f"{job['job_date']} - {job['customer_name']} - {job['service_name']}"
        )
        for job in all_jobs
    }
    selected_job_id = st.selectbox(
        "Auftrag auswählen",
        options=list(job_options),
        format_func=lambda option: job_options[option],
        key="edit_job_select",
    )
    selected_job = next(
        job
        for job in all_jobs
        if job["id"] == selected_job_id
    )

    with st.form("edit_job_form", border=True):
        customer_id = st.selectbox(
            "Kunde",
            options=list(customer_options),
            index=list(customer_options).index(selected_job["customer_id"]),
            format_func=lambda option: customer_options[option],
            key=f"edit_job_customer_{selected_job_id}",
        )
        service_id = st.selectbox(
            "Dienstleistung",
            options=list(service_options),
            index=list(service_options).index(selected_job["service_id"]),
            format_func=lambda option: service_options[option],
            key=f"edit_job_service_{selected_job_id}",
        )
        description = st.text_area(
            "Beschreibung",
            value=str(selected_job["description"] or ""),
            key=f"edit_job_description_{selected_job_id}",
        )
        job_date = st.date_input(
            "Datum",
            value=date.fromisoformat(str(selected_job["job_date"])),
            key=f"edit_job_date_{selected_job_id}",
        )
        start_time = st.time_input(
            "Startzeit",
            value=time.fromisoformat(str(selected_job["start_time"] or "09:00")),
            key=f"edit_job_start_time_{selected_job_id}",
        )
        estimated_duration_minutes = st.number_input(
            "Geschätzte Dauer in Minuten",
            min_value=15,
            value=int(selected_job["estimated_duration_minutes"] or 60),
            step=15,
            key=f"edit_job_duration_{selected_job_id}",
        )
        price = st.number_input(
            "Preis in EUR",
            min_value=0.0,
            value=float(selected_job["price"]),
            step=1.0,
            key=f"edit_job_price_{selected_job_id}",
        )
        status = st.selectbox(
            "Auftragsstatus",
            JOB_STATUSES,
            index=JOB_STATUSES.index(str(selected_job["status"])),
            key=f"edit_job_status_{selected_job_id}",
        )
        payment_status = st.selectbox(
            "Zahlungsstatus",
            PAYMENT_STATUSES,
            index=PAYMENT_STATUSES.index(str(selected_job["payment_status"])),
            key=f"edit_job_payment_status_{selected_job_id}",
        )
        amount_paid = st.number_input(
            "Bereits bezahlt in EUR",
            min_value=0.0,
            value=float(selected_job["amount_paid"]),
            step=1.0,
            key=f"edit_job_amount_paid_{selected_job_id}",
        )
        notes = st.text_area(
            "Notizen",
            value=str(selected_job["notes"] or ""),
            key=f"edit_job_notes_{selected_job_id}",
        )

        edit_submitted = st.form_submit_button(
            "Änderungen speichern",
            type="primary",
        )

    if edit_submitted:
        try:
            update_job(
                job_id=selected_job_id,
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
            st.success("Auftrag wurde aktualisiert.")
else:
    st.caption("Noch keine Aufträge zum Bearbeiten vorhanden.")

st.subheader("Auftrag löschen")

if all_jobs:
    with st.form("delete_job_form", border=True):
        job_id = st.selectbox(
            "Auftrag auswählen",
            options=list(job_options),
            format_func=lambda option: job_options[option],
            key="delete_job_select",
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