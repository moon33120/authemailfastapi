import logging

from fastapi import FastAPI

import database
import models
from auth.login import router as login_router
from auth.register import router as register_router
from config import settings


logging.basicConfig(level=logging.INFO)

app = FastAPI(title=settings.app_name, version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    """Application startup hook: ensure database tables exist."""
    models.Base.metadata.create_all(bind=database.engine)
    logging.info("Startup complete. Database initialized.")


@app.get("/")
def root() -> dict:
    return {"message": "OK", "app": settings.app_name}


# Include auth routes
app.include_router(register_router)
app.include_router(login_router)
