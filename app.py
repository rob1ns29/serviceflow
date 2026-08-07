"""Startpunkt der ServiceFlow-Anwendung."""

import streamlit as st

from src.database import initialize_database

st.set_page_config(
    page_title="ServiceFlow",
    page_icon=":material/build:",
    layout="wide",
)

initialize_database()

st.title("ServiceFlow")
st.write("Verwaltung fuer lokale Dienstleistungsbetriebe")