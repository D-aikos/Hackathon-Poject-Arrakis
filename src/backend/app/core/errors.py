from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def error_envelope(code: str, message: str, details: dict = None):
    return {"error": {"code": code, "message": message, "details": details or {}}}

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    code_map = {
        400: "INVALID_REQUEST",
        404: "NOT_FOUND",
        409: "CONFLICT",
        500: "INTERNAL_ERROR"
    }
    code = code_map.get(exc.status_code, "UNKNOWN_ERROR")
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        code = exc.detail["code"]
        message = exc.detail.get("message", "An error occurred")
    else:
        message = str(exc.detail)
    return JSONResponse(status_code=exc.status_code, content=error_envelope(code, message))

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content=error_envelope("INVALID_REQUEST", "Request validation failed", {"errors": exc.errors()})
    )
