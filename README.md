# ServiceFlow

ServiceFlow ist eine lokale Verwaltungs-App für kleine Dienstleistungsbetriebe. Sie hilft beispielsweise Gartenpflegen, Reinigungsdiensten, mobilen Friseuren und Hausmeisterdiensten dabei, Kunden, Dienstleistungen, Aufträge sowie Einnahmen und Kosten übersichtlich zu verwalten.

Das Projekt ist als Lern- und Portfolio-Projekt mit Python, Streamlit und SQLite entstanden.

## Problemstellung

Kleine Dienstleistungsbetriebe verwalten Kunden, Termine und Finanzen häufig über Notizzettel, Tabellen oder verschiedene Einzelprogramme. ServiceFlow bündelt diese Informationen in einer lokalen Anwendung und schafft eine klare Übersicht über Aufträge und wirtschaftliche Kennzahlen.

## Funktionen

- Kunden anlegen, suchen, bearbeiten und löschen
- Dienstleistungen anlegen, bearbeiten und löschen
- Aufträge anlegen, filtern, bearbeiten und löschen
- Sicherheitsabfragen vor dem Löschen von Kunden, Dienstleistungen und Aufträgen
- Kosten und zusätzliche Einnahmen erfassen
- Dashboard mit Kunden-, Auftrags- und Monatskennzahlen
- Auswertungen für Umsatz, Kosten und Gewinn
- Umsatz nach Dienstleistung
- Aufträge nach Status
- Wichtigste Kunden nach bezahltem Umsatz
- Dauerhafte lokale Speicherung in einer SQLite-Datenbank
- Automatisierte Tests für Datenbank, Kunden, Dienstleistungen, Aufträge, Finanzen und Auswertungen

## Technologien

- Python
- Streamlit
- SQLite
- Pandas
- Git und GitHub
- unittest

## Lokale Installation

```bash
git clone rob1ns29
cd serviceflow
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Screenshots

### Dashboard

![Dashboard](dashboard.png)


### Auftragsübersicht

![Auftragsübersicht](jobs.png)