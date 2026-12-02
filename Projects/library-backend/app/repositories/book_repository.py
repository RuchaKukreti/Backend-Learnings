from app import database
from app.models.book import Book
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db

def get_book_repository(
    db: Session = Depends(get_db)
):
    return BookRepository(db)

class BookRepository:
    def __init__(self, db: Session):
        self.db = db
    def get_all_books(self):
        return self.db.scalars(select(Book)).all()

    def get_book_by_title(self, title: str):
        return self.db.scalar(select(Book).where(Book.title == title))

    def update_book(self, title: str, book_data: dict):
        book = self.db.scalar(select(Book).where(Book.title == title))
        if book:
            for key, value in book_data.items():
                setattr(book,key,value)
            self.db.commit()
        return book

    def create_book(self, book_data: dict):
        book_dict = book_data.model_dump()
        book = Book(**book_dict)
        self.db.add(book)
        self.db.commit()
        return book

    def delete_book(self, title: str):
        book = self.db.scalar(select(Book).where(Book.title == title))
        if book:
            self.db.delete(book)
            self.db.commit()
        return book