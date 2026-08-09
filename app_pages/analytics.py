"""Auswertungsseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.analytics import get_monthly_financial_overview


def format_currency(amount: float) -> str:
    """Formatiert einen Betrag inklusive moeglichem Minuszeichen."""
    return f"{amount:.2f} EUR"


st.title("Auswertungen")

financial_overview = get_monthly_financial_overview()

if financial_overview:
    for row in financial_overview:
        st.subheader(row["month"])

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
    st.info("Noch keine Finanzdaten fuer Auswertungen vorhanden.")