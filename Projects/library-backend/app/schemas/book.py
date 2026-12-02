# This contains DTOs for book apis request and response structures
# It leverages pydantic library functionalities for constraints and validation

from pydantic import BaseModel, Field

class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150, description="Title of the book")
    author: str = Field(min_length=1, max_length=100, description="Author of the book")
    description: str | None = Field(default=None, max_length=500, description="Description of the book")
    published_year: int | None = Field(default=None, ge=0, description="Year the book was published")
    isbn: str | None = Field(default=None, max_length=20, description="ISBN of the book")
    created_at: str | None = Field(default=None, description="Creation timestamp of the book record")
    updated_at: str | None = Field(default=None, description="Last update timestamp of the book record")
    
class BookResponse(BookCreate):
    id: int = Field(..., description="ID of the book")
    created_at: str | None = Field(default=None, description="Creation timestamp of the book record")
    updated_at: str | None = Field(default=None, description="Last update timestamp of the book record")
    
class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150, description="Title of the book")
    author: str | None = Field(default=None, min_length=1, max_length=100, description="Author of the book")
    description: str | None = Field(default=None, max_length=500, description="Description of the book")
    published_year: int | None = Field(default=None, ge=0, description="Year the book was published")
    isbn: str | None = Field(default=None, max_length=20, description="ISBN of the book")
    created_at: str | None = Field(default=None, description="Creation timestamp of the book record")
    updated_at: str | None = Field(default=None, description="Last update timestamp of the book record")
