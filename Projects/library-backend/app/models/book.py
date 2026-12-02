# db entity ->book

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Book(Base):
    __tablename__ = "books"
    id : Mapped[int] =mapped_column(Integer, primary_key=True)
    title : Mapped[str] =mapped_column(String(100), nullable =False)
    author : Mapped[str] =mapped_column(String(100), nullable =False)
    description : Mapped[str] =mapped_column(String(500), nullable =True)
    published_year : Mapped[int] =mapped_column(Integer, nullable =True)
    isbn : Mapped[str] =mapped_column(String(20), nullable =True)
    created_at : Mapped[str] =mapped_column(String(50), nullable =True)
    updated_at : Mapped[str] =mapped_column(String(50), nullable =True)
  
    
    