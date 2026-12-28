from fastapi import FastAPI

from app.api.routes import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import configure_logging
from app.core.middleware import RequestLoggingMiddleware
from app.repositories.department_repository import DepartmentRepository
from app.repositories.employee_repository import EmployeeRepository
from app.services.department_service import DepartmentService
from app.services.employee_service import EmployeeService


def create_app() -> FastAPI:
    configure_logging()
    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
    )

    department_repository = DepartmentRepository()
    employee_repository = EmployeeRepository()
    application.state.department_service = DepartmentService(
        department_repository,
        employee_repository,
    )
    application.state.employee_service = EmployeeService(
        employee_repository,
        department_repository,
    )

    register_exception_handlers(application)
    application.add_middleware(RequestLoggingMiddleware)
    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()