# book service does all the business logic for the books entity
from fastapi import Depends
from app.repositories.book_repository import (
    BookRepository,
    get_book_repository
)
from app.repositories.book_repository import BookRepository

def get_book_service(repository: BookRepository = Depends(get_book_repository)):
    return BookService(repository)

class BookService:
    def __init__(self, repository: BookRepository):
        self.repository = repository
        
    def get_all_books(self):
        return self.repository.get_all_books()

    def get_book_by_title(self, title:str):
        return self.repository.get_book_by_title(title)
    
    def update_book(self, title: str, book_data: dict):
        return self.repository.update_book(title, book_data)

    def create_book(self, book_data: dict):
        return self.repository.create_book(book_data)

    def delete_book(self, title: str):
        return self.repository.delete_book(title)