from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)


class EmployeeCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    salary: Decimal = Field(gt=0)
    designation: str = Field(min_length=1, max_length=100)
    department_id: UUID

    @field_validator("first_name", "last_name", "designation")
    @classmethod
    def normalize_non_empty_text(cls, value: str) -> str:
        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("This field must not be empty.")
        return normalized_value


class EmployeeUpdate(EmployeeCreate):
    pass


class EmployeePatch(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    salary: Decimal | None = Field(default=None, gt=0)
    designation: str | None = Field(default=None, min_length=1, max_length=100)
    department_id: UUID | None = None

    @field_validator("first_name", "last_name", "designation")
    @classmethod
    def normalize_non_empty_text(cls, value: str | None) -> str | None:
        if value is None:
            return None

        normalized_value = value.strip()
        if not normalized_value:
            raise ValueError("This field must not be empty.")
        return normalized_value

    @model_validator(mode="after")
    def require_changes(self) -> "EmployeePatch":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Fields must not be null.")
        return self


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: UUID
    first_name: str
    last_name: str
    email: str
    salary: Decimal
    designation: str
    department_id: UUID
    is_active: bool
    deleted_at: datetime | None


class EmployeeListQuery(BaseModel):
    search: str | None = None
    department_id: UUID | None = None
    include_inactive: bool = False
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    sort_by: Literal[
        "first_name",
        "last_name",
        "email",
        "salary",
        "designation",
    ] = "last_name"
    sort_order: Literal["asc", "desc"] = "asc"

    @field_validator("search")
    @classmethod
    def normalize_search(cls, value: str | None) -> str | None:
        normalized_search = value.strip() if value is not None else None
        return normalized_search or None


class EmployeeListResponse(BaseModel):
    items: list[EmployeeRead]
    total: int
    limit: int
    offset: int