from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class Department:
    department_id: UUID
    name: str
