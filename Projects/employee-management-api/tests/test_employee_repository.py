from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from app.models.employee import Employee
from app.repositories.employee_repository import EmployeeRepository


def test_list_employees_excludes_inactive_by_default() -> None:
    repository = EmployeeRepository()
    department_id = uuid4()
    active_employee = Employee(
        employee_id=uuid4(),
        first_name="Active",
        last_name="Employee",
        email="active@example.com",
        salary=Decimal("50000"),
        designation="Engineer",
        department_id=department_id,
    )
    inactive_employee = Employee(
        employee_id=uuid4(),
        first_name="Inactive",
        last_name="Employee",
        email="inactive@example.com",
        salary=Decimal("60000"),
        designation="Engineer",
        department_id=department_id,
        is_active=False,
        deleted_at=datetime.now(timezone.utc),
    )
    repository.create(active_employee)
    repository.create(inactive_employee)
    query = {
        "search": None,
        "department_id": None,
        "limit": 20,
        "offset": 0,
        "sort_by": "last_name",
        "sort_order": "asc",
    }

    active_results, active_total = repository.list_employees(
        **query,
        include_inactive=False,
    )
    all_results, all_total = repository.list_employees(
        **query,
        include_inactive=True,
    )

    assert active_total == 1
    assert [employee.employee_id for employee in active_results] == [
        active_employee.employee_id,
    ]
    assert all_total == 2
    assert {employee.employee_id for employee in all_results} == {
        active_employee.employee_id,
        inactive_employee.employee_id,
    }
