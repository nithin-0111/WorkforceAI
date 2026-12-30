"""Employee and employee skill request and response schemas."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class EmployeeSkillCreate(BaseModel):
    skill_name: str = Field(min_length=1, max_length=100)
    years_experience: int = Field(default=0, ge=0, le=80)


class EmployeeSkillRead(EmployeeSkillCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class EmployeeCreate(BaseModel):
    employee_number: str = Field(min_length=1, max_length=30, pattern=r"^[A-Za-z0-9_-]+$")
    first_name: str = Field(min_length=1, max_length=80)
    last_name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    job_title: str = Field(min_length=1, max_length=120)
    department_id: int = Field(gt=0)
    hire_date: date | None = None
    skills: list[EmployeeSkillCreate] = Field(default_factory=list, max_length=50)


class EmployeeUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=80)
    last_name: str | None = Field(default=None, min_length=1, max_length=80)
    email: EmailStr | None = None
    job_title: str | None = Field(default=None, min_length=1, max_length=120)
    department_id: int | None = Field(default=None, gt=0)
    hire_date: date | None = None
    skills: list[EmployeeSkillCreate] | None = Field(default=None, max_length=50)

    @model_validator(mode="after")
    def reject_null_for_non_nullable_fields(self):
        for field_name in ("first_name", "last_name", "email", "job_title", "department_id"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class EmployeeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_number: str
    first_name: str
    last_name: str
    email: EmailStr
    job_title: str
    department_id: int
    department_name: str | None = None
    hire_date: date | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    skills: list[EmployeeSkillRead]
