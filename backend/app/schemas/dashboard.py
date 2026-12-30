"""Workforce dashboard response schemas."""

from pydantic import BaseModel

from app.schemas.employee import EmployeeRead


class DepartmentDistribution(BaseModel):
    department_id: int
    department_name: str
    employee_count: int


class WorkforceSummary(BaseModel):
    total_employees: int
    active_employees: int
    department_count: int
    distribution_by_department: list[DepartmentDistribution]
    recent_employees: list[EmployeeRead]
