from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, status

from app.models.department import Department
from app.schemas.department import DepartmentPatch, DepartmentRead, DepartmentWrite
from app.schemas.error import ErrorResponse
from app.services.department_service import DepartmentService

router = APIRouter(tags=["departments"])


def get_department_service(request: Request) -> DepartmentService:
    return request.app.state.department_service


@router.get("/departments", response_model=list[DepartmentRead])
def list_departments(
    service: DepartmentService = Depends(get_department_service),
) -> list[Department]:
    return service.list_departments()


@router.get(
    "/departments/{department_id}",
    response_model=DepartmentRead,
    responses={
        404: {"model": ErrorResponse, "description": "Department not found."},
        422: {"model": ErrorResponse, "description": "Invalid department ID."},
    },
)
def get_department(
    department_id: UUID,
    service: DepartmentService = Depends(get_department_service),
) -> Department:
    return service.get_department(department_id)


@router.post(
    "/departments",
    response_model=DepartmentRead,
    status_code=status.HTTP_201_CREATED,
    responses={
        422: {"model": ErrorResponse, "description": "Invalid department data."},
    },
)
def create_department(
    department_data: DepartmentWrite,
    service: DepartmentService = Depends(get_department_service),
) -> Department:
    return service.create_department(department_data.name)


@router.put(
    "/departments/{department_id}",
    response_model=DepartmentRead,
    responses={
        404: {"model": ErrorResponse, "description": "Department not found."},
        422: {"model": ErrorResponse, "description": "Invalid department data."},
    },
)
def replace_department(
    department_id: UUID,
    department_data: DepartmentWrite,
    service: DepartmentService = Depends(get_department_service),
) -> Department:
    return service.update_department(department_id, department_data.name)


@router.patch(
    "/departments/{department_id}",
    response_model=DepartmentRead,
    responses={
        404: {"model": ErrorResponse, "description": "Department not found."},
        422: {"model": ErrorResponse, "description": "Invalid department data."},
    },
)
def update_department(
    department_id: UUID,
    department_data: DepartmentPatch,
    service: DepartmentService = Depends(get_department_service),
) -> Department:
    return service.update_department(department_id, department_data.name)


@router.delete(
    "/departments/{department_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse, "description": "Department not found."},
        409: {
            "model": ErrorResponse,
            "description": "Department is referenced by an employee.",
        },
        422: {"model": ErrorResponse, "description": "Invalid department ID."},
    },
)
def delete_department(
    department_id: UUID,
    service: DepartmentService = Depends(get_department_service),
) -> Response:
    service.delete_department(department_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
