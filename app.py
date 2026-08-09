"""Startpunkt der ServiceFlow-Anwendung."""

import streamlit as st

from src.database import initialize_database

st.set_page_config(
    page_title="ServiceFlow",
    page_icon=":material/build:",
    layout="wide",
)

initialize_database()

page = st.navigation(
    [
        st.Page(
            "app_pages/dashboard.py",
            title="Dashboard",
            icon=":material/dashboard:",
        ),
        st.Page(
            "app_pages/customers.py",
            title="Kunden",
            icon=":material/people:",
        ),
        st.Page(
            "app_pages/services.py",
            title="Dienstleistungen",
            icon=":material/design_services:",
        ),
        st.Page(
            "app_pages/jobs.py",
            title="Auftraege",
            icon=":material/event_note:",
        ),
        st.Page(
            "app_pages/finances.py",
            title="Einnahmen und Kosten",
            icon=":material/account_balance_wallet:",
        ),
        st.Page(
            "app_pages/analytics.py",
            title="Auswertungen",
            icon=":material/analytics:",
        ),
    ],
    position="sidebar",
)

page.run()