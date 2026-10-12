import sys
from pathlib import Path

# Ensure project root (containing 'src') is in sys.path
_root = Path(__file__).resolve().parent.parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from src.backend.app.api.routes import cases, evidence, investigations, reports
from src.backend.app.core.config import settings
from src.backend.app.core.errors import (
    http_exception_handler,
    validation_exception_handler,
)
from src.backend.app.core.logging import setup_logging
from starlette.exceptions import HTTPException as StarletteHTTPException

setup_logging()

app = FastAPI(title="Arrakis API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(cases.router, prefix="/api/cases", tags=["cases"])
app.include_router(evidence.router, prefix="/api/cases", tags=["evidence"])
app.include_router(investigations.router, prefix="/api/cases", tags=["investigations"])
app.include_router(reports.router, prefix="/api/cases", tags=["reports"])

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "schema_version": "0.1.0",
        "gemini_mode": settings.GEMINI_MODE
    }
