from __future__ import annotations

import os
from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue
from sqlalchemy import or_, select

from data_models import Author, Book, db

app = Flask(__name__)
app.secret_key = "book-alchemy-secret-key"

basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
)

db.init_app(app)


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_int(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def cover_url(isbn: str | None) -> str | None:
    if not isbn:
        return None
    return f"https://covers.openlibrary.org/b/isbn/{isbn}-M.jpg"


@app.route("/")
def home() -> ResponseReturnValue:
    sort_by = request.args.get("sort") or request.args.get("sort_by") or "title"
    keyword = request.args.get("search") or request.args.get("q") or ""
    statement = select(Book).join(Author)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(Book.title.ilike(pattern), Author.name.ilike(pattern))
        )
    if sort_by == "author":
        statement = statement.order_by(Author.name)
    else:
        statement = statement.order_by(Book.title)
    books = db.session.scalars(statement).all()
    return render_template(
        "home.html",
        books=books,
        cover_url=cover_url,
        keyword=keyword,
        sort_by=sort_by,
    )


@app.route("/add_author", methods=["GET", "POST"])
def add_author() -> ResponseReturnValue:
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            author = Author(
                name=name,
                birth_date=parse_date(request.form.get("birthdate")),
                date_of_death=parse_date(request.form.get("date_of_death")),
            )
            db.session.add(author)
            db.session.commit()
            flash(f'Author "{name}" was added successfully.')
    return render_template("add_author.html")


@app.route("/add_book", methods=["GET", "POST"])
def add_book() -> ResponseReturnValue:
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author_id = parse_int(request.form.get("author_id"))
        if title and author_id:
            book = Book(
                title=title,
                isbn=request.form.get("isbn", "").strip() or None,
                publication_year=parse_int(request.form.get("publication_year")),
                author_id=author_id,
            )
            db.session.add(book)
            db.session.commit()
            flash(f'Book "{title}" was added successfully.')
    authors = db.session.scalars(select(Author).order_by(Author.name)).all()
    return render_template("add_book.html", authors=authors)


@app.route("/book/<int:book_id>/delete", methods=["POST"])
def delete_book(book_id: int) -> ResponseReturnValue:
    book = db.session.get(Book, book_id)
    if book is not None:
        author = book.author
        title = book.title
        db.session.delete(book)
        db.session.commit()
        if author is not None and not author.books:
            db.session.delete(author)
            db.session.commit()
        flash(f'Book "{title}" was deleted successfully.')
    return redirect(url_for("home"))


@app.route("/author/<int:author_id>/delete", methods=["POST"])
def delete_author(author_id: int) -> ResponseReturnValue:
    author = db.session.get(Author, author_id)
    if author is not None:
        name = author.name
        db.session.delete(author)
        db.session.commit()
        flash(f'Author "{name}" and all their books were deleted successfully.')
    return redirect(url_for("home"))


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
