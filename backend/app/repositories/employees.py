"""Employee database operations."""

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.employee import Employee


class EmployeeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, employee_id: int) -> Employee | None:
        return self.db.scalar(
            select(Employee)
            .options(selectinload(Employee.skills), selectinload(Employee.department))
            .where(Employee.id == employee_id)
        )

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
        statement = select(Employee).options(
            selectinload(Employee.skills), selectinload(Employee.department)
        )
        count_statement = select(func.count()).select_from(Employee)
        filters = []
        if is_active is not None:
            filters.append(Employee.is_active.is_(is_active))
        elif not include_inactive:
            filters.append(Employee.is_active.is_(True))
        if department_id is not None:
            filters.append(Employee.department_id == department_id)
        if search:
            term = f"%{search.strip()}%"
            filters.append(
                or_(
                    Employee.first_name.ilike(term),
                    Employee.last_name.ilike(term),
                    (Employee.first_name + " " + Employee.last_name).ilike(term),
                )
            )
        if filters:
            statement = statement.where(*filters)
            count_statement = count_statement.where(*filters)
        employees = list(self.db.scalars(statement.order_by(Employee.id).offset(offset).limit(limit)).all())
        total = self.db.scalar(count_statement) or 0
        return employees, total

    def add(self, employee: Employee) -> Employee:
        self.db.add(employee)
        self.db.flush()
        self.db.refresh(employee)
        return employee
