from threading import Lock
from uuid import UUID
from uuid import uuid4

from app.models.department import Department

SEEDED_DEPARTMENTS = (
    Department(UUID("10000000-0000-0000-0000-000000000001"), "Engineering"),
    Department(UUID("10000000-0000-0000-0000-000000000002"), "Human Resources"),
    Department(UUID("10000000-0000-0000-0000-000000000003"), "Finance"),
)


class DepartmentRepository:
    def __init__(self) -> None:
        self._departments = {
            department.department_id: department
            for department in SEEDED_DEPARTMENTS
        }
        self._lock = Lock()

    def list_all(self) -> list[Department]:
        with self._lock:
            departments = list(self._departments.values())
        return sorted(departments, key=lambda department: department.name.casefold())

    def exists(self, department_id: UUID) -> bool:
        with self._lock:
            return department_id in self._departments

    def get_by_id(self, department_id: UUID) -> Department | None:
        with self._lock:
            return self._departments.get(department_id)

    def create(self, name: str) -> Department:
        department = Department(department_id=uuid4(), name=name)
        with self._lock:
            self._departments[department.department_id] = department
        return department

    def update(self, department_id: UUID, name: str) -> Department | None:
        with self._lock:
            if department_id not in self._departments:
                return None

            department = Department(department_id=department_id, name=name)
            self._departments[department_id] = department
            return department

    def delete(self, department_id: UUID) -> bool:
        with self._lock:
            return self._departments.pop(department_id, None) is not None
