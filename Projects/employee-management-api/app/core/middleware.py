import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.logging_config import (
    get_request_path_for_log,
    reset_request_id,
    set_request_id,
)

logger = logging.getLogger("app.request")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = str(uuid4())
        started_at = perf_counter()
        request.state.request_id = request_id
        request.state.started_at = started_at
        request_id_token = set_request_id(request_id)

        try:
            response = await call_next(request)
            duration_ms = (perf_counter() - started_at) * 1000
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
            route_path = get_request_path_for_log(request)

            logger.info(
                (
                    "Request completed method=%s path=%s "
                    "status_code=%s duration_ms=%.2f"
                ),
                request.method,
                route_path,
                response.status_code,
                duration_ms,
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": route_path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
            return response
        finally:
            reset_request_id(request_id_token)
