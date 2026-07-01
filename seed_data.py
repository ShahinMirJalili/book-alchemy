from __future__ import annotations

from datetime import date

from app import app
from data_models import Author, Book, db

AUTHORS: list[tuple[str, date, date]] = [
    ("Jane Austen", date(1775, 12, 16), date(1817, 7, 18)),
    ("George Orwell", date(1903, 6, 25), date(1950, 1, 21)),
    ("Mary Shelley", date(1797, 8, 30), date(1851, 2, 1)),
    ("Leo Tolstoy", date(1828, 9, 9), date(1910, 11, 20)),
    ("Fyodor Dostoevsky", date(1821, 11, 11), date(1881, 2, 9)),
    ("Virginia Woolf", date(1882, 1, 25), date(1941, 3, 28)),
]

BOOKS: list[tuple[str, str, int, str]] = [
    ("Pride and Prejudice", "9780141439518", 1813, "Jane Austen"),
    ("Emma", "9780141439587", 1815, "Jane Austen"),
    ("1984", "9780451524935", 1949, "George Orwell"),
    ("Animal Farm", "9780451526342", 1945, "George Orwell"),
    ("Frankenstein", "9780141439471", 1818, "Mary Shelley"),
    ("War and Peace", "9781400079988", 1869, "Leo Tolstoy"),
    ("Anna Karenina", "9780143035008", 1877, "Leo Tolstoy"),
    ("Crime and Punishment", "9780143058144", 1866, "Fyodor Dostoevsky"),
    ("The Idiot", "9780375702242", 1869, "Fyodor Dostoevsky"),
    ("Mrs Dalloway", "9780156628709", 1925, "Virginia Woolf"),
]


def seed() -> None:
    with app.app_context():
        db.create_all()
        if db.session.scalars(db.select(Author)).first() is not None:
            return
        authors: dict[str, Author] = {}
        for name, birth, death in AUTHORS:
            author = Author(name=name, birth_date=birth, date_of_death=death)
            db.session.add(author)
            authors[name] = author
        db.session.flush()
        for title, isbn, year, author_name in BOOKS:
            book = Book(
                title=title,
                isbn=isbn,
                publication_year=year,
                author_id=authors[author_name].id,
            )
            db.session.add(book)
        db.session.commit()


if __name__ == "__main__":
    seed()
