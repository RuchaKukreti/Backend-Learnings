# It registers all the API routes for the application
from fastapi import FastAPI
from app.controllers import book_controller

app = FastAPI()

app.include_router(book_controller.router, prefix="/api")
