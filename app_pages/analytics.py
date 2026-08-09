"""Auswertungsseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.analytics import (
    get_job_counts_by_status,
    get_monthly_financial_overview,
    get_revenue_by_service,
    get_top_customers,
)


def format_currency(amount: float) -> str:
    """Formatiert einen Betrag inklusive möglichem Minuszeichen."""
    return f"{amount:.2f} EUR"


st.title("Auswertungen")

financial_overview = get_monthly_financial_overview()

if financial_overview:
    st.subheader("Monatliche Werte")

    for row in financial_overview:
        st.markdown(f"**{row['month']}**")

        with st.container(horizontal=True):
            st.metric(
                "Umsatz",
                format_currency(row["revenue"]),
                border=True,
            )
            st.metric(
                "Kosten",
                format_currency(row["expenses"]),
                border=True,
            )
            st.metric(
                "Gewinn",
                format_currency(row["profit"]),
                border=True,
            )
else:
    st.info("Noch keine Finanzdaten für Auswertungen vorhanden.")

revenue_by_service = get_revenue_by_service()

if revenue_by_service:
    st.subheader("Umsatz nach Dienstleistung")

    with st.container(horizontal=True):
        for service in revenue_by_service:
            st.metric(
                str(service["service_name"]),
                format_currency(float(service["revenue"])),
                border=True,
            )

status_counts = get_job_counts_by_status()

if status_counts:
    st.subheader("Aufträge nach Status")

    with st.container(horizontal=True):
        for status_count in status_counts:
            st.metric(
                str(status_count["status"]),
                int(status_count["job_count"]),
                border=True,
            )

top_customers = get_top_customers()

if top_customers:
    st.subheader("Wichtigste Kunden nach Umsatz")

    with st.container(horizontal=True):
        for customer in top_customers:
            label = (
                f"{customer['customer_name']} "
                f"({customer['job_count']} Aufträge)"
            )
            st.metric(
                label,
                format_currency(float(customer["revenue"])),
                border=True,
            )