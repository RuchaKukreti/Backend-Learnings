import logging
from uuid import UUID

from app.core.exceptions import DepartmentInUseError, DepartmentNotFoundError
from app.models.department import Department
from app.repositories.department_repository import DepartmentRepository
from app.repositories.employee_repository import EmployeeRepository

logger = logging.getLogger(__name__)


class DepartmentService:
    def __init__(
        self,
        department_repository: DepartmentRepository,
        employee_repository: EmployeeRepository,
    ) -> None:
        self._department_repository = department_repository
        self._employee_repository = employee_repository

    def list_departments(self) -> list[Department]:
        return self._department_repository.list_all()

    def get_department(self, department_id: UUID) -> Department:
        department = self._department_repository.get_by_id(department_id)
        if department is None:
            raise DepartmentNotFoundError(str(department_id))
        return department

    def create_department(self, name: str) -> Department:
        department = self._department_repository.create(name)
        logger.info("Department created")
        return department

    def update_department(self, department_id: UUID, name: str) -> Department:
        department = self._department_repository.update(department_id, name)
        if department is None:
            raise DepartmentNotFoundError(str(department_id))
        logger.info("Department updated")
        return department

    def delete_department(self, department_id: UUID) -> None:
        if not self._department_repository.exists(department_id):
            raise DepartmentNotFoundError(str(department_id))
        if self._employee_repository.has_department_reference(department_id):
            logger.warning(
                "Department deletion blocked: department is referenced by an employee",
            )
            raise DepartmentInUseError(str(department_id))
        if not self._department_repository.delete(department_id):
            raise DepartmentNotFoundError(str(department_id))
        logger.info("Department deleted")
