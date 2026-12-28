from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.models.employee import Employee
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeListQuery,
    EmployeeListResponse,
    EmployeePatch,
    EmployeeRead,
    EmployeeUpdate,
)
from app.schemas.error import ErrorResponse
from app.services.employee_service import EmployeeService

router = APIRouter(tags=["employees"])


def get_employee_service(request: Request) -> EmployeeService:
    return request.app.state.employee_service


@router.post(
    "/employees",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse, "description": "Employee email already exists."},
        422: {"model": ErrorResponse, "description": "Invalid employee data."},
    },
)
def create_employee(
    employee_data: EmployeeCreate,
    service: EmployeeService = Depends(get_employee_service),
) -> Employee:
    return service.create_employee(employee_data)


@router.get(
    "/employees/{employee_id}",
    response_model=EmployeeRead,
    responses={
        404: {"model": ErrorResponse, "description": "Employee not found."},
        422: {"model": ErrorResponse, "description": "Invalid employee ID."},
    },
)
def get_employee(
    employee_id: UUID,
    service: EmployeeService = Depends(get_employee_service),
) -> Employee:
    return service.get_employee(employee_id)


@router.put(
    "/employees/{employee_id}",
    response_model=EmployeeRead,
    responses={
        404: {"model": ErrorResponse, "description": "Employee not found."},
        409: {"model": ErrorResponse, "description": "Employee email already exists."},
        422: {"model": ErrorResponse, "description": "Invalid employee data."},
    },
)
def replace_employee(
    employee_id: UUID,
    employee_data: EmployeeUpdate,
    service: EmployeeService = Depends(get_employee_service),
) -> Employee:
    return service.update_employee(employee_id, employee_data)


@router.patch(
    "/employees/{employee_id}",
    response_model=EmployeeRead,
    responses={
        404: {"model": ErrorResponse, "description": "Employee not found."},
        409: {"model": ErrorResponse, "description": "Employee email already exists."},
        422: {"model": ErrorResponse, "description": "Invalid employee data."},
    },
)
def update_employee(
    employee_id: UUID,
    employee_data: EmployeePatch,
    service: EmployeeService = Depends(get_employee_service),
) -> Employee:
    return service.patch_employee(employee_id, employee_data)


@router.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Employee not found."},
        422: {"model": ErrorResponse, "description": "Invalid employee ID."},
    },
)
def delete_employee(
    employee_id: UUID,
    service: EmployeeService = Depends(get_employee_service),
) -> Response:
    service.delete_employee(employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/employees",
    response_model=EmployeeListResponse,
    responses={422: {"model": ErrorResponse, "description": "Invalid list parameters."}},
)
def list_employees(
    search: str | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: Literal[
        "first_name",
        "last_name",
        "email",
        "salary",
        "designation",
    ] = Query(default="last_name"),
    sort_order: Literal["asc", "desc"] = Query(default="asc"),
    service: EmployeeService = Depends(get_employee_service),
) -> EmployeeListResponse:
    query = EmployeeListQuery(
        search=search,
        department_id=department_id,
        include_inactive=include_inactive,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    employees, total = service.list_employees(query)
    return EmployeeListResponse(
        items=employees,
        total=total,
        limit=query.limit,
        offset=query.offset,
    )
