import logging

import requests

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from api.routes import router

from ingestion.database import get_connection

from memory.short_term import client

from config.settings import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL
)


app = FastAPI(
    title="BSNL FTTH Agentic RAG API",
    description="LangGraph + Ollama + PostgreSQL + Valkey",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():

    return {
        "application": "BSNL FTTH Agentic RAG",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health():

    services = {}

    try:

        with get_connection() as conn:
            conn.execute("SELECT 1")

        services["postgresql"] = "healthy"

    except Exception:
        services["postgresql"] = "unhealthy"

    try:

        client.ping()

        services["valkey"] = "healthy"

    except Exception:
        services["valkey"] = "unhealthy"

    try:

        response = requests.get(
            f"{OLLAMA_BASE_URL}/api/tags",
            timeout=5
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        available = any(
            model.get("name") == OLLAMA_MODEL
            for model in models
        )

        services["ollama"] = (
            "healthy" if available else "model_missing"
        )

    except Exception:
        services["ollama"] = "unhealthy"

    healthy = all(
        status == "healthy"
        for status in services.values()
    )

    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "healthy" if healthy else "degraded",
            "services": services
        }
    )


@app.exception_handler(Exception)
async def handle_exception(
    request: Request,
    exc: Exception
):

    logging.error(
        "Request failed: %s",
        type(exc).__name__
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal service error"
        }
    )



from fastapi.exceptions import RequestValidationError


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):

    return JSONResponse(
        status_code=422,
        content={
            "detail": "Invalid request data"
        }
    )


from api.auth import auth_router
app.include_router(auth_router)

from monitoring.metrics import setup_monitoring

setup_monitoring(app)
