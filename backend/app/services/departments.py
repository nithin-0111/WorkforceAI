"""Department business operations."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.repositories.departments import DepartmentRepository


class DepartmentService:
    def __init__(self, db: Session):
        self.repository = DepartmentRepository(db)

    def list(self, *, include_inactive: bool = False):
        return [self._serialize(department, count) for department, count in self.repository.list(include_inactive=include_inactive)]

    def get(self, department_id: int):
        result = self.repository.get(department_id)
        if result is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
        return self._serialize(*result)

    @staticmethod
    def _serialize(department, count: int) -> dict:
        return {
            "id": department.id,
            "name": department.name,
            "description": department.description,
            "is_active": department.is_active,
            "employee_count": count,
        }
