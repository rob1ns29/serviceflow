"""Dienstleistungsseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.services import BILLING_TYPES, add_service, get_services

st.title("Dienstleistungen")

with st.form("service_form", border=True):
    st.subheader("Neue Dienstleistung anlegen")

    name = st.text_input("Name")
    description = st.text_area("Beschreibung")
    standard_price = st.number_input(
        "Standardpreis in EUR",
        min_value=0.0,
        step=1.0,
    )
    billing_type = st.selectbox("Abrechnungsart", BILLING_TYPES)

    submitted = st.form_submit_button("Dienstleistung speichern", type="primary")

if submitted:
    try:
        add_service(
            name=name,
            description=description,
            standard_price=standard_price,
            billing_type=billing_type,
        )
    except ValueError as error:
        st.error(str(error))
    else:
        st.success("Dienstleistung wurde gespeichert.")

st.divider()
st.subheader("Dienstleistungsuebersicht")

services = get_services()

if services:
    service_rows = [
        {
            "Name": service["name"],
            "Beschreibung": service["description"],
            "Standardpreis": f"{service['standard_price']:.2f} EUR",
            "Abrechnungsart": service["billing_type"],
        }
        for service in services
    ]
    st.dataframe(service_rows, hide_index=True)
else:
    st.info("Noch keine Dienstleistungen vorhanden.")