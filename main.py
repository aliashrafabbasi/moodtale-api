from dotenv import load_dotenv

load_dotenv()

import os

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from db.database import Base, engine
from routers import api_router
from core.exceptions import http_exception_handler, validation_exception_handler

app = FastAPI(
    title="MoodTale API",
    description="Mood-based interactive storytelling API",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

cors_origins = os.getenv("CORS_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
