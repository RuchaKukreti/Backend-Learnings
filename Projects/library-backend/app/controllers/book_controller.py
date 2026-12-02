# Controller for handling book-related operations

#endpoints for book

#User can
#1. view all the books
#2. view a particular book by title
#3. borrow a book
#4. a new book entry can be created
#5. a book entry can be updated
#6. a book entry can be deleted

from fastapi import Depends, APIRouter
from app.services.book_service import BookService, get_book_service
from app.schemas.book import BookCreate, BookUpdate, BookResponse
router = APIRouter()

@router.get("/books")
def get_all_books(service : BookService = Depends(get_book_service)):
    return service.get_all_books()

@router.get("/books/{title}")
def get_book(title: str,service: BookService =Depends(get_book_service)):
    return service.get_book_by_title(title)

@router.patch("/books/{title}", response_model=BookResponse)
def update_book(title: str, book_data: BookUpdate, service: BookService = Depends(get_book_service)):
    return service.update_book(title, book_data)

@router.post("/books", response_model=BookResponse)
def create_book(book_data: BookCreate, service: BookService = Depends(get_book_service)):
    return service.create_book(book_data)

@router.delete("/books/{title}", response_model=BookResponse)
def delete_book(title: str, service: BookService = Depends(get_book_service)):
    return service.delete_book(title)