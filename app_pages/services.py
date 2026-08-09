"""Dienstleistungsseite der ServiceFlow-Anwendung."""

import streamlit as st

from src.services import (
    BILLING_TYPES,
    add_service,
    delete_service,
    get_services,
    update_service,
)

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

all_services = get_services()

st.subheader("Dienstleistung bearbeiten")

if all_services:
    service_options = {
        service["id"]: str(service["name"])
        for service in all_services
    }
    selected_service_id = st.selectbox(
        "Dienstleistung auswählen",
        options=list(service_options),
        format_func=lambda option: service_options[option],
        key="edit_service_select",
    )
    selected_service = next(
        service
        for service in all_services
        if service["id"] == selected_service_id
    )

    with st.form("edit_service_form", border=True):
        name = st.text_input(
            "Name",
            value=str(selected_service["name"]),
            key=f"edit_service_name_{selected_service_id}",
        )
        description = st.text_area(
            "Beschreibung",
            value=str(selected_service["description"] or ""),
            key=f"edit_service_description_{selected_service_id}",
        )
        standard_price = st.number_input(
            "Standardpreis in EUR",
            min_value=0.0,
            value=float(selected_service["standard_price"]),
            step=1.0,
            key=f"edit_service_price_{selected_service_id}",
        )
        billing_type = st.selectbox(
            "Abrechnungsart",
            BILLING_TYPES,
            index=BILLING_TYPES.index(str(selected_service["billing_type"])),
            key=f"edit_service_billing_type_{selected_service_id}",
        )

        edit_submitted = st.form_submit_button(
            "Änderungen speichern",
            type="primary",
        )

    if edit_submitted:
        try:
            update_service(
                service_id=selected_service_id,
                name=name,
                description=description,
                standard_price=standard_price,
                billing_type=billing_type,
            )
        except ValueError as error:
            st.error(str(error))
        else:
            st.success("Dienstleistung wurde aktualisiert.")
else:
    st.caption("Noch keine Dienstleistungen zum Bearbeiten vorhanden.")

st.subheader("Dienstleistung löschen")

if all_services:
    with st.form("delete_service_form", border=True):
        service_id = st.selectbox(
            "Dienstleistung auswählen",
            options=list(service_options),
            format_func=lambda option: service_options[option],
            key="delete_service_select",
        )
        deletion_confirmed = st.checkbox(
            "Ich bestätige, dass diese Dienstleistung gelöscht werden soll."
        )
        delete_submitted = st.form_submit_button(
            "Dienstleistung löschen",
            type="secondary",
        )

    if delete_submitted:
        if not deletion_confirmed:
            st.warning("Bestätige die Löschung mit dem Kontrollkästchen.")
        else:
            try:
                delete_service(service_id)
            except ValueError as error:
                st.error(str(error))
            else:
                st.success("Dienstleistung wurde gelöscht.")
else:
    st.caption("Noch keine Dienstleistungen zum Löschen vorhanden.")

st.subheader("Dienstleistungsübersicht")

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