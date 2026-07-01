from __future__ import annotations

from collections.abc import Iterator

import pytest
from flask.testing import FlaskClient
from sqlalchemy import select

from app import app
from data_models import Author, Book, db


@pytest.fixture
def client() -> Iterator[FlaskClient]:
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as test_client:
        yield test_client
    with app.app_context():
        db.session.remove()
        db.drop_all()


def create_author(client: FlaskClient, name: str) -> None:
    client.post(
        "/add_author",
        data={"name": name, "birthdate": "1900-01-01", "date_of_death": ""},
    )


def author_id_by_name(name: str) -> int:
    with app.app_context():
        author = db.session.scalars(select(Author).filter_by(name=name)).first()
        assert author is not None
        return author.id


def test_home_returns_ok(client: FlaskClient) -> None:
    response = client.get("/")
    assert response.status_code == 200


def test_add_author_creates_record(client: FlaskClient) -> None:
    create_author(client, "Jane Austen")
    with app.app_context():
        authors = db.session.scalars(select(Author)).all()
    assert len(authors) == 1
    assert authors[0].name == "Jane Austen"


def test_add_book_shows_on_home(client: FlaskClient) -> None:
    create_author(client, "George Orwell")
    client.post(
        "/add_book",
        data={
            "title": "1984",
            "isbn": "9780451524935",
            "publication_year": "1949",
            "author_id": str(author_id_by_name("George Orwell")),
        },
    )
    response = client.get("/")
    assert b"1984" in response.data
    assert b"George Orwell" in response.data


def test_search_filters_books(client: FlaskClient) -> None:
    create_author(client, "Mary Shelley")
    client.post(
        "/add_book",
        data={
            "title": "Frankenstein",
            "isbn": "9780141439471",
            "publication_year": "1818",
            "author_id": str(author_id_by_name("Mary Shelley")),
        },
    )
    found = client.get("/?search=Franken")
    assert b"Frankenstein" in found.data
    missing = client.get("/?search=zzznotfound")
    assert b"Frankenstein" not in missing.data


def test_sort_by_author_returns_ok(client: FlaskClient) -> None:
    response = client.get("/?sort=author")
    assert response.status_code == 200


def test_delete_book_removes_book_and_lonely_author(client: FlaskClient) -> None:
    create_author(client, "Leo Tolstoy")
    client.post(
        "/add_book",
        data={
            "title": "War and Peace",
            "isbn": "9781400079988",
            "publication_year": "1869",
            "author_id": str(author_id_by_name("Leo Tolstoy")),
        },
    )
    with app.app_context():
        book = db.session.scalars(select(Book)).first()
        assert book is not None
        book_id = book.id
    client.post(f"/book/{book_id}/delete", follow_redirects=True)
    with app.app_context():
        assert db.session.scalars(select(Book)).all() == []
        assert db.session.scalars(select(Author)).all() == []
