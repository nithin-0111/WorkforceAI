"""Department retrieval API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.db.session import get_db
from app.models.user import UserRole
from app.schemas.department import DepartmentRead
from app.services.departments import DepartmentService

router = APIRouter(prefix="/departments", tags=["departments"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=list[DepartmentRead])
def list_departments(
    db: DbSession,
    include_inactive: bool = False,
    _: None = Depends(require_roles(UserRole.ADMIN, UserRole.HR, UserRole.MANAGER)),
):
    return DepartmentService(db).list(include_inactive=include_inactive)


@router.get("/{department_id}", response_model=DepartmentRead)
def get_department(
    department_id: int,
    db: DbSession,
    _: None = Depends(require_roles(UserRole.ADMIN, UserRole.HR, UserRole.MANAGER)),
):
    return DepartmentService(db).get(department_id)
