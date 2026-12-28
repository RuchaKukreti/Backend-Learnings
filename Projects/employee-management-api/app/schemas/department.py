from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DepartmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    department_id: UUID
    name: str


class DepartmentWrite(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized_name = value.strip()
        if not normalized_name:
            raise ValueError("Department name must not be empty.")
        return normalized_name


class DepartmentPatch(BaseModel):
    name: str = Field(min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized_name = value.strip()
        if not normalized_name:
            raise ValueError("Department name must not be empty.")
        return normalized_name
