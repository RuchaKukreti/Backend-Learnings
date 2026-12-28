from dataclasses import replace
from datetime import datetime, timezone
import logging
from uuid import UUID, uuid4

from app.core.exceptions import DepartmentReferenceNotFoundError, EmployeeNotFoundError
from app.models.employee import Employee
from app.repositories.department_repository import DepartmentRepository
from app.repositories.employee_repository import EmployeeRepository
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeListQuery,
    EmployeePatch,
    EmployeeUpdate,
)

logger = logging.getLogger(__name__)


class EmployeeService:
    def __init__(
        self,
        employee_repository: EmployeeRepository,
        department_repository: DepartmentRepository,
    ) -> None:
        self._employee_repository = employee_repository
        self._department_repository = department_repository

    def create_employee(self, employee_data: EmployeeCreate) -> Employee:
        self._validate_department(employee_data.department_id)

        employee = Employee(
            employee_id=uuid4(),
            first_name=employee_data.first_name,
            last_name=employee_data.last_name,
            email=str(employee_data.email).casefold(),
            salary=employee_data.salary,
            designation=employee_data.designation,
            department_id=employee_data.department_id,
        )
        created_employee = self._employee_repository.create(employee)
        logger.info("Employee created")
        return created_employee

    def get_employee(self, employee_id: UUID) -> Employee:
        employee = self._employee_repository.get_by_id(employee_id)
        if employee is None:
            raise EmployeeNotFoundError(str(employee_id))
        return employee

    def update_employee(
        self,
        employee_id: UUID,
        employee_data: EmployeeUpdate,
    ) -> Employee:
        employee = self.get_employee(employee_id)
        self._validate_department(employee_data.department_id)
        updated_employee = replace(
            employee,
            first_name=employee_data.first_name,
            last_name=employee_data.last_name,
            email=str(employee_data.email).casefold(),
            salary=employee_data.salary,
            designation=employee_data.designation,
            department_id=employee_data.department_id,
        )
        result = self._employee_repository.update(updated_employee)
        if result is None:
            raise EmployeeNotFoundError(str(employee_id))
        logger.info("Employee updated")
        return result

    def patch_employee(
        self,
        employee_id: UUID,
        employee_data: EmployeePatch,
    ) -> Employee:
        employee = self.get_employee(employee_id)
        if employee_data.department_id is not None:
            self._validate_department(employee_data.department_id)

        updates = employee_data.model_dump(exclude_unset=True)
        if employee_data.email is not None:
            updates["email"] = str(employee_data.email).casefold()

        updated_employee = replace(employee, **updates)
        result = self._employee_repository.update(updated_employee)
        if result is None:
            raise EmployeeNotFoundError(str(employee_id))
        logger.info("Employee updated")
        return result

    def delete_employee(self, employee_id: UUID) -> None:
        employee = self._employee_repository.deactivate(
            employee_id,
            datetime.now(timezone.utc),
        )
        if employee is None:
            raise EmployeeNotFoundError(str(employee_id))
        logger.info("Employee deactivation completed")

    def list_employees(
        self,
        query: EmployeeListQuery,
    ) -> tuple[list[Employee], int]:
        return self._employee_repository.list_employees(
            search=query.search,
            department_id=query.department_id,
            include_inactive=query.include_inactive,
            limit=query.limit,
            offset=query.offset,
            sort_by=query.sort_by,
            sort_order=query.sort_order,
        )

    def _validate_department(self, department_id: UUID) -> None:
        if not self._department_repository.exists(department_id):
            logger.warning(
                "Employee operation rejected: referenced department does not exist",
            )
            raise DepartmentReferenceNotFoundError(str(department_id))
        logger.debug("Employee department reference validated")