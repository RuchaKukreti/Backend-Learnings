from decimal import Decimal
from uuid import uuid4

import pytest

from app.core.exceptions import (
    DepartmentReferenceNotFoundError,
    DuplicateEmployeeEmailError,
)
from app.repositories.department_repository import DepartmentRepository
from app.repositories.employee_repository import EmployeeRepository
from app.schemas.employee import EmployeeCreate
from app.services.employee_service import EmployeeService


def test_create_employee_stores_normalized_data() -> None:
    department_repository = DepartmentRepository()
    service = EmployeeService(EmployeeRepository(), department_repository)
    department_id = department_repository.list_all()[0].department_id
    employee_data = EmployeeCreate(
        first_name="Asha",
        last_name="Rao",
        email=" ASHA@EXAMPLE.COM ",
        salary=Decimal("75000"),
        designation="Engineer",
        department_id=department_id,
    )

    employee = service.create_employee(employee_data)

    assert employee.email == "asha@example.com"
    assert employee.department_id == department_id
    assert employee.is_active is True
    assert employee.deleted_at is None


def test_create_employee_rejects_duplicate_email_case_insensitively() -> None:
    department_repository = DepartmentRepository()
    service = EmployeeService(EmployeeRepository(), department_repository)
    department_id = department_repository.list_all()[0].department_id
    employee_data = EmployeeCreate(
        first_name="Asha",
        last_name="Rao",
        email="asha@example.com",
        salary=Decimal("75000"),
        designation="Engineer",
        department_id=department_id,
    )
    duplicate_employee = employee_data.model_copy(
        update={"email": "ASHA@example.com"},
    )
    service.create_employee(employee_data)

    with pytest.raises(DuplicateEmployeeEmailError):
        service.create_employee(duplicate_employee)


def test_create_employee_rejects_unknown_department() -> None:
    service = EmployeeService(EmployeeRepository(), DepartmentRepository())
    employee_data = EmployeeCreate(
        first_name="Asha",
        last_name="Rao",
        email="asha@example.com",
        salary=Decimal("75000"),
        designation="Engineer",
        department_id=uuid4(),
    )

    with pytest.raises(DepartmentReferenceNotFoundError):
        service.create_employee(employee_data)