"""Finanzseite der ServiceFlow-Anwendung."""

from __future__ import annotations

import streamlit as st

from src.finances import (
    EXPENSE_CATEGORIES,
    add_additional_income,
    add_expense,
    get_additional_incomes,
    get_expenses,
)
from src.jobs import get_jobs

st.title("Einnahmen und Kosten")

jobs = get_jobs()
job_options = {"Keinem Auftrag zuordnen": None}
job_options.update(
    {
        f"#{job['id']} - {job['customer_name']} - {job['service_name']}": job["id"]
        for job in jobs
    }
)

expenses_tab, income_tab = st.tabs(["Kosten erfassen", "Einnahme erfassen"])

with expenses_tab:
    with st.form("expense_form", border=True):
        st.subheader("Neue Kosten erfassen")

        description = st.text_input("Beschreibung")
        category = st.selectbox("Kategorie", EXPENSE_CATEGORIES)
        amount = st.number_input(
            "Betrag in EUR",
            min_value=0.0,
            step=1.0,
        )
        expense_date = st.date_input("Datum")
        selected_job = st.selectbox(
            "Zugehoeriger Auftrag",
            options=list(job_options),
        )

        submitted_expense = st.form_submit_button("Kosten speichern", type="primary")

    if submitted_expense:
        try:
            add_expense(
                description=description,
                category=category,
                amount=amount,
                expense_date=expense_date.isoformat(),
                job_id=job_options[selected_job],
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Kosten wurden gespeichert.")

with income_tab:
    with st.form("income_form", border=True):
        st.subheader("Zusaetzliche Einnahme erfassen")

        description = st.text_input("Beschreibung")
        amount = st.number_input(
            "Betrag in EUR",
            min_value=0.0,
            step=1.0,
        )
        income_date = st.date_input("Datum")

        submitted_income = st.form_submit_button(
            "Einnahme speichern",
            type="primary",
        )

    if submitted_income:
        try:
            add_additional_income(
                description=description,
                amount=amount,
                income_date=income_date.isoformat(),
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Einnahme wurde gespeichert.")

st.divider()
st.subheader("Kostenuebersicht")

expenses = get_expenses()

if expenses:
    expense_rows = [
        {
            "Datum": expense["expense_date"],
            "Beschreibung": expense["description"],
            "Kategorie": expense["category"],
            "Betrag": f"{expense['amount']:.2f} EUR",
            "Auftrag": expense["job_id"] if expense["job_id"] is not None else "-",
        }
        for expense in expenses
    ]
    st.dataframe(expense_rows, hide_index=True)
else:
    st.info("Noch keine Kosten vorhanden.")

st.subheader("Zusaetzliche Einnahmen")

additional_incomes = get_additional_incomes()

if additional_incomes:
    income_rows = [
        {
            "Datum": income["income_date"],
            "Beschreibung": income["description"],
            "Betrag": f"{income['amount']:.2f} EUR",
        }
        for income in additional_incomes
    ]
    st.dataframe(income_rows, hide_index=True)
else:
    st.info("Noch keine zusaetzlichen Einnahmen vorhanden.")