import logging
from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging_config import get_request_path_for_log
from app.schemas.error import ErrorItem, ErrorResponse

logger = logging.getLogger("app.errors")


class ApplicationError(Exception):
    status_code = 500
    code = "application_error"


class DuplicateEmployeeEmailError(ApplicationError):
    status_code = 409
    code = "duplicate_employee_email"

    def __init__(self, email: str) -> None:
        super().__init__(f"An employee with email '{email}' already exists.")


class DepartmentReferenceNotFoundError(ApplicationError):
    status_code = 422
    code = "invalid_department_reference"

    def __init__(self, department_id: str) -> None:
        super().__init__(f"Department '{department_id}' does not exist.")


class DepartmentNotFoundError(ApplicationError):
    status_code = 404
    code = "department_not_found"

    def __init__(self, department_id: str) -> None:
        super().__init__(f"Department '{department_id}' does not exist.")


class DepartmentInUseError(ApplicationError):
    status_code = 409
    code = "department_in_use"

    def __init__(self, department_id: str) -> None:
        super().__init__(
            f"Department '{department_id}' is referenced by an employee.",
        )


class EmployeeNotFoundError(ApplicationError):
    status_code = 404
    code = "employee_not_found"

    def __init__(self, employee_id: str) -> None:
        super().__init__(f"Employee '{employee_id}' does not exist.")


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: list[ErrorItem] | None = None,
) -> JSONResponse:
    request_id = request.state.request_id
    response_body = ErrorResponse(
        error={
            "code": code,
            "message": message,
            "details": details or [],
        },
        request_id=request_id,
    )
    headers = {"X-Request-ID": request_id}
    started_at = getattr(request.state, "started_at", None)
    if started_at is not None:
        duration_ms = (perf_counter() - started_at) * 1000
        headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"

    return JSONResponse(
        status_code=status_code,
        content=response_body.model_dump(mode="json"),
        headers=headers,
    )


async def application_error_handler(
    request: Request,
    exc: ApplicationError,
) -> JSONResponse:
    return _error_response(
        request,
        status_code=exc.status_code,
        code=exc.code,
        message=str(exc),
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    code = {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
        422: "validation_error",
    }.get(exc.status_code, "http_error")
    message = exc.detail if isinstance(exc.detail, str) else "Request failed."
    return _error_response(
        request,
        status_code=exc.status_code,
        code=code,
        message=message,
    )


async def request_validation_error_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    details = [
        ErrorItem(
            field=".".join(str(location) for location in error["loc"]),
            message=str(error["msg"]),
        )
        for error in exc.errors()
    ]
    return _error_response(
        request,
        status_code=422,
        code="validation_error",
        message="Request validation failed.",
        details=details,
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    route_path = get_request_path_for_log(request)
    started_at = getattr(request.state, "started_at", None)
    duration_ms = (
        (perf_counter() - started_at) * 1000
        if started_at is not None
        else 0.0
    )
    logger.error(
        (
            "Unhandled request exception method=%s path=%s "
            "status_code=500 duration_ms=%.2f"
        ),
        request.method,
        route_path,
        duration_ms,
        extra={
            "request_id": request.state.request_id,
            "method": request.method,
            "path": route_path,
            "status_code": 500,
            "duration_ms": duration_ms,
        },
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return _error_response(
        request,
        status_code=500,
        code="internal_server_error",
        message="An unexpected error occurred.",
    )


def register_exception_handlers(application: FastAPI) -> None:
    application.add_exception_handler(
        ApplicationError,
        application_error_handler,
    )
    application.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )
    application.add_exception_handler(
        RequestValidationError,
        request_validation_error_handler,
    )
    application.add_exception_handler(Exception, unhandled_exception_handler)