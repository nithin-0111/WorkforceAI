"""Employee business operations and validation."""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.department import Department
from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill
from app.repositories.employees import EmployeeRepository
from app.schemas.employee import EmployeeCreate, EmployeeUpdate


class EmployeeService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EmployeeRepository(db)

    def create(self, data: EmployeeCreate) -> Employee:
        self._require_department(data.department_id)
        employee = Employee(**data.model_dump(exclude={"skills"}))
        employee.skills = [EmployeeSkill(**skill.model_dump()) for skill in data.skills]
        try:
            result = self.repository.add(employee)
            self.db.commit()
            return result
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Employee number, email, or skill already exists") from exc

    def list(
        self,
        *,
        offset: int,
        limit: int,
        include_inactive: bool,
        search: str | None = None,
        department_id: int | None = None,
        is_active: bool | None = None,
    ) -> tuple[list[Employee], int]:
        return self.repository.list(
            offset=offset,
            limit=limit,
            include_inactive=include_inactive,
            search=search,
            department_id=department_id,
            is_active=is_active,
        )

    def get(self, employee_id: int) -> Employee:
        employee = self.repository.get(employee_id)
        if employee is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
        return employee

    def update(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        employee = self.get(employee_id)
        values = data.model_dump(exclude_unset=True, exclude={"skills"})
        if "department_id" in values and values["department_id"] is not None:
            self._require_department(values["department_id"])
        for key, value in values.items():
            setattr(employee, key, value)
        if data.skills is not None:
            employee.skills.clear()
            self.db.flush()
            employee.skills = [EmployeeSkill(**skill.model_dump()) for skill in data.skills]
        try:
            self.db.commit()
            return self.get(employee_id)
        except IntegrityError as exc:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Employee email or skill already exists") from exc

    def deactivate(self, employee_id: int) -> Employee:
        employee = self.get(employee_id)
        employee.is_active = False
        self.db.commit()
        return self.get(employee_id)

    def _require_department(self, department_id: int) -> None:
        if self.db.scalar(select(Department.id).where(Department.id == department_id, Department.is_active.is_(True))) is None:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Active department not found")
