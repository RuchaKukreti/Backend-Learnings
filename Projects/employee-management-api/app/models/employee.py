from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class Employee:
    employee_id: UUID
    first_name: str
    last_name: str
    email: str
    salary: Decimal
    designation: str
    department_id: UUID
    is_active: bool = True
    deleted_at: datetime | None = None