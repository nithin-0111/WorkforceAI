"""Employee database operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.employee import Employee


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, employee_id: int) -> Employee | None:
        return self.db.scalar(
            select(Employee).options(selectinload(Employee.skills)).where(Employee.id == employee_id)
        )

    def list(self, *, offset: int, limit: int, include_inactive: bool) -> list[Employee]:
        statement = select(Employee).options(selectinload(Employee.skills)).order_by(Employee.id)
        if not include_inactive:
            statement = statement.where(Employee.is_active.is_(True))
        return list(self.db.scalars(statement.offset(offset).limit(limit)).all())

    def add(self, employee: Employee) -> Employee:
        self.db.add(employee)
        self.db.flush()
        self.db.refresh(employee)
        return employee
