import logging
from contextvars import ContextVar, Token
from pathlib import Path
from threading import Lock

from fastapi import Request


LOG_DIRECTORY = Path(__file__).resolve().parents[2] / "logs"
LOG_FILE = LOG_DIRECTORY / "app.log"

_request_id_context: ContextVar[str] = ContextVar("request_id", default="-")
_configuration_lock = Lock()


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.__dict__.setdefault("request_id", _request_id_context.get())
        return True


def set_request_id(request_id: str) -> Token[str]:
    return _request_id_context.set(request_id)


def reset_request_id(token: Token[str]) -> None:
    _request_id_context.reset(token)


def get_request_path_for_log(request: Request) -> str:
    route_path = getattr(request.scope.get("route"), "path", None)
    if not isinstance(route_path, str):
        return request.url.path

    actual_segments = [segment for segment in request.url.path.split("/") if segment]
    route_segments = [segment for segment in route_path.split("/") if segment]
    prefix_length = len(actual_segments) - len(route_segments)
    if prefix_length < 0:
        return route_path

    path_segments = actual_segments[:prefix_length] + route_segments
    path = "/" + "/".join(path_segments)
    return f"{path}/" if request.url.path.endswith("/") and path != "/" else path


def configure_logging() -> None:
    application_logger = logging.getLogger("app")
    log_file = LOG_FILE.resolve()
    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s %(levelname)s %(name)s "
            "request_id=%(request_id)s %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    with _configuration_lock:
        application_logger.setLevel(logging.DEBUG)
        application_logger.propagate = False

        file_handler = next(
            (
                handler
                for handler in application_logger.handlers
                if isinstance(handler, logging.FileHandler)
                and Path(handler.baseFilename).resolve() == log_file
            ),
            None,
        )
        if file_handler is not None:
            for handler in application_logger.handlers[:]:
                if handler is not file_handler:
                    application_logger.removeHandler(handler)
                    handler.close()
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            if not any(
                isinstance(existing_filter, RequestIdFilter)
                for existing_filter in file_handler.filters
            ):
                file_handler.addFilter(RequestIdFilter())
            return

        for handler in application_logger.handlers[:]:
            application_logger.removeHandler(handler)
            handler.close()

        LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        file_handler.addFilter(RequestIdFilter())
        application_logger.addHandler(file_handler)
