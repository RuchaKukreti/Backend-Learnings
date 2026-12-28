from dataclasses import replace
from datetime import datetime
from threading import Lock
from uuid import UUID

from app.core.exceptions import DuplicateEmployeeEmailError
from app.models.employee import Employee


class EmployeeRepository:
    def __init__(self) -> None:
        self._employees: dict[UUID, Employee] = {}
        self._lock = Lock()

    def create(self, employee: Employee) -> Employee:
        with self._lock:
            if any(
                existing.email.casefold() == employee.email.casefold()
                for existing in self._employees.values()
            ):
                raise DuplicateEmployeeEmailError(employee.email)

            self._employees[employee.employee_id] = employee
        return employee

    def get_by_id(self, employee_id: UUID) -> Employee | None:
        with self._lock:
            return self._employees.get(employee_id)

    def update(self, employee: Employee) -> Employee | None:
        with self._lock:
            if employee.employee_id not in self._employees:
                return None

            if any(
                existing_id != employee.employee_id
                and existing.email.casefold() == employee.email.casefold()
                for existing_id, existing in self._employees.items()
            ):
                raise DuplicateEmployeeEmailError(employee.email)

            self._employees[employee.employee_id] = employee
        return employee

    def deactivate(
        self,
        employee_id: UUID,
        deleted_at: datetime,
    ) -> Employee | None:
        with self._lock:
            employee = self._employees.get(employee_id)
            if employee is None:
                return None
            if not employee.is_active:
                return employee

            deactivated_employee = replace(
                employee,
                is_active=False,
                deleted_at=deleted_at,
            )
            self._employees[employee_id] = deactivated_employee
            return deactivated_employee

    def has_department_reference(self, department_id: UUID) -> bool:
        with self._lock:
            return any(
                employee.department_id == department_id
                for employee in self._employees.values()
            )

    def list_employees(
        self,
        *,
        search: str | None,
        department_id: UUID | None,
        include_inactive: bool,
        limit: int,
        offset: int,
        sort_by: str,
        sort_order: str,
    ) -> tuple[list[Employee], int]:
        with self._lock:
            employees = list(self._employees.values())

        search_term = search.casefold() if search is not None else None
        filtered_employees = [
            employee
            for employee in employees
            if (include_inactive or employee.is_active)
            and (department_id is None or employee.department_id == department_id)
            and (
                search_term is None
                or search_term
                in (
                    f"{employee.first_name} {employee.last_name} {employee.email}"
                ).casefold()
            )
        ]
        total = len(filtered_employees)

        filtered_employees.sort(key=lambda employee: str(employee.employee_id))
        if sort_by == "salary":
            filtered_employees.sort(
                key=lambda employee: employee.salary,
                reverse=sort_order == "desc",
            )
        else:
            filtered_employees.sort(
                key=lambda employee: getattr(employee, sort_by).casefold(),
                reverse=sort_order == "desc",
            )

        return filtered_employees[offset : offset + limit], total