"""Kundenseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.customers import (
    add_customer,
    delete_customer,
    get_customers,
    update_customer,
)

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

all_customers = get_customers()

st.subheader("Kunden bearbeiten")

if all_customers:
    customer_options = {
        customer["id"]: f"{customer['first_name']} {customer['last_name']}"
        for customer in all_customers
    }
    selected_customer_id = st.selectbox(
        "Kunde auswählen",
        options=list(customer_options),
        format_func=lambda option: customer_options[option],
        key="edit_customer_select",
    )
    selected_customer = next(
        customer
        for customer in all_customers
        if customer["id"] == selected_customer_id
    )

    with st.form("edit_customer_form", border=True):
        first_name = st.text_input(
            "Vorname",
            value=str(selected_customer["first_name"]),
            key=f"edit_first_name_{selected_customer_id}",
        )
        last_name = st.text_input(
            "Nachname",
            value=str(selected_customer["last_name"]),
            key=f"edit_last_name_{selected_customer_id}",
        )
        phone = st.text_input(
            "Telefonnummer",
            value=str(selected_customer["phone"]),
            key=f"edit_phone_{selected_customer_id}",
        )
        email = st.text_input(
            "E-Mail-Adresse",
            value=str(selected_customer["email"]),
            key=f"edit_email_{selected_customer_id}",
        )
        address = st.text_area(
            "Adresse",
            value=str(selected_customer["address"]),
            key=f"edit_address_{selected_customer_id}",
        )
        notes = st.text_area(
            "Notizen",
            value=str(selected_customer["notes"]),
            key=f"edit_notes_{selected_customer_id}",
        )

        edit_submitted = st.form_submit_button(
            "Änderungen speichern",
            type="primary",
        )

    if edit_submitted:
        try:
            update_customer(
                customer_id=selected_customer_id,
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
            st.success("Kunde wurde aktualisiert.")
else:
    st.caption("Noch keine Kunden zum Bearbeiten vorhanden.")

st.subheader("Kunde löschen")

if all_customers:
    with st.form("delete_customer_form", border=True):
        customer_id = st.selectbox(
            "Kunde auswählen",
            options=list(customer_options),
            format_func=lambda option: customer_options[option],
            key="delete_customer_select",
        )
        deletion_confirmed = st.checkbox(
            "Ich bestätige, dass dieser Kunde gelöscht werden soll."
        )
        delete_submitted = st.form_submit_button(
            "Kunden löschen",
            type="secondary",
        )

    if delete_submitted:
        if not deletion_confirmed:
            st.warning("Bestätige die Löschung mit dem Kontrollkästchen.")
        else:
            try:
                delete_customer(customer_id)
            except ValueError as error:
                st.error(str(error))
            else:
                st.success("Kunde wurde gelöscht.")
else:
    st.caption("Noch keine Kunden zum Löschen vorhanden.")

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