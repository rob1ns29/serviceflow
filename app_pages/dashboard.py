"""Dashboard-Seite der ServiceFlow-Anwendung."""

import streamlit as st

from src.analytics import get_dashboard_metrics

st.title("Dashboard")

metrics = get_dashboard_metrics()

st.subheader("Auftraege und Kunden")

with st.container(horizontal=True):
    st.metric(
        "Kunden",
        metrics["customer_count"],
        border=True,
    )
    st.metric(
        "Offene Auftraege",
        metrics["open_job_count"],
        border=True,
    )
    st.metric(
        "Erledigte Auftraege",
        metrics["completed_job_count"],
        border=True,
    )
    st.metric(
        "Unbezahlte Betraege",
        f"{metrics['unpaid_amount']:.2f} EUR",
        border=True,
    )

st.subheader("Aktueller Monat")

with st.container(horizontal=True):
    st.metric(
        "Umsatz",
        f"{metrics['monthly_revenue']:.2f} EUR",
        border=True,
    )
    st.metric(
        "Kosten",
        f"{metrics['monthly_expenses']:.2f} EUR",
        border=True,
    )
    st.metric(
        "Geschaetzter Gewinn",
        f"{metrics['monthly_profit']:.2f} EUR",
        border=True,
    )