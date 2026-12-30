"""Aggregate queries used by the workforce overview."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.department import Department
from app.models.employee import Employee


class DashboardRepository:
    def __init__(self, db: Session):
        self.db = db

    def summary(self) -> dict:
        total = self.db.scalar(select(func.count(Employee.id))) or 0
        active = self.db.scalar(
            select(func.count(Employee.id)).where(Employee.is_active.is_(True))
        ) or 0
        department_count = self.db.scalar(
            select(func.count(Department.id)).where(Department.is_active.is_(True))
        ) or 0
        distribution = self.db.execute(
            select(Department.id, Department.name, func.count(Employee.id))
            .outerjoin(
                Employee,
                (Employee.department_id == Department.id) & Employee.is_active.is_(True),
            )
            .where(Department.is_active.is_(True))
            .group_by(Department.id, Department.name)
            .order_by(Department.name)
        ).all()
        recent = list(
            self.db.scalars(
                select(Employee)
                .options(selectinload(Employee.skills), selectinload(Employee.department))
                .order_by(Employee.created_at.desc(), Employee.id.desc())
                .limit(5)
            ).all()
        )
        return {
            "total_employees": total,
            "active_employees": active,
            "department_count": department_count,
            "distribution_by_department": [
                {"department_id": department_id, "department_name": name, "employee_count": count}
                for department_id, name, count in distribution
            ],
            "recent_employees": recent,
        }
