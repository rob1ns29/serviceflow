"""Kundenseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.customers import add_customer, get_customers

st.title("Kunden")

with st.form("customer_form", border=True):
    st.subheader("Neuen Kunden anlegen")

    first_name = st.text_input("Vorname")
    last_name = st.text_input("Nachname")
    phone = st.text_input("Telefonnummer")
    email = st.text_input("E-Mail-Adresse")
    address = st.text_area("Adresse")
    notes = st.text_area("Notizen")

    submitted = st.form_submit_button("Kunden speichern", type="primary")

if submitted:
    try:
        add_customer(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            email=email,
            address=address,
            notes=notes,
        )
    except ValueError as error:
        st.error(str(error))
    else:
        st.success("Kunde wurde gespeichert.")

st.divider()
st.subheader("Kundenübersicht")

search_term = st.text_input(
    "Kunden suchen",
    placeholder="Name, Telefonnummer oder E-Mail",
)

customers = get_customers(search_term)

if customers:
    customer_rows = [
        {
            "Name": f"{customer['first_name']} {customer['last_name']}",
            "Telefon": customer["phone"],
            "E-Mail": customer["email"],
            "Adresse": customer["address"],
        }
        for customer in customers
    ]
    st.dataframe(customer_rows, hide_index=True)
else:
    st.info("Keine passenden Kunden gefunden.")