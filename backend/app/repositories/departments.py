"""Department database operations."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.department import Department
from app.models.employee import Employee


class DepartmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, *, include_inactive: bool = False) -> list[tuple[Department, int]]:
        statement = (
            select(Department, func.count(Employee.id))
            .outerjoin(Employee, (Employee.department_id == Department.id) & Employee.is_active.is_(True))
            .group_by(Department.id)
            .order_by(Department.name)
        )
        if not include_inactive:
            statement = statement.where(Department.is_active.is_(True))
        return list(self.db.execute(statement).all())

    def get(self, department_id: int) -> tuple[Department, int] | None:
        statement = (
            select(Department, func.count(Employee.id))
            .outerjoin(Employee, (Employee.department_id == Department.id) & Employee.is_active.is_(True))
            .where(Department.id == department_id)
            .group_by(Department.id)
        )
        return self.db.execute(statement).one_or_none()
