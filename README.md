# Book Alchemy

Eine digitale Bibliothek mit Flask und SQLAlchemy (ORM). Autoren und Bücher werden
in einer SQLite-Datenbank verwaltet: anlegen, durchsuchen, sortieren und löschen.

Masterschool-Projekt (Object Oriented Programming, Week 4 – Object Relational Mapping).

## Features

- Autoren anlegen (`/add_author`)
- Bücher anlegen mit Autoren-Auswahl (`/add_book`)
- Startseite listet alle Bücher mit Autor und Cover (über die ISBN, Open Library API)
- Suche nach Titel oder Autorenname
- Sortierung nach Titel oder Autor
- Buch löschen; der Autor wird automatisch entfernt, wenn er kein Buch mehr hat
- Autor löschen inklusive aller seiner Bücher (Cascade)

## Tech Stack

- Python 3, Flask
- Flask-SQLAlchemy / SQLAlchemy 2.0 (typisierte Modelle mit `Mapped`)
- SQLite

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py             # optional: Beispieldaten einspielen
python app.py
```

Die App läuft anschließend auf `http://localhost:5002/`.

## Tests

```bash
pytest -q
```

## Projektstruktur

```
app.py            Flask-Routen und Anwendungslogik
data_models.py    SQLAlchemy-Modelle (Author, Book)
seed_data.py      Beispieldaten
templates/        home.html, add_author.html, add_book.html
static/           style.css
data/             SQLite-Datenbank (library.sqlite, wird erzeugt)
```
