"""Employee API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_csrf, require_roles
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services.employees import EmployeeService

router = APIRouter(prefix="/employees", tags=["employees"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post(
    "",
    response_model=EmployeeRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.HR)), Depends(require_csrf)],
)
def create_employee(payload: EmployeeCreate, db: DbSession):
    return EmployeeService(db).create(payload)


@router.get("", response_model=list[EmployeeRead])
def list_employees(
    db: DbSession,
    response: Response,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    include_inactive: bool = False,
    search: str | None = Query(default=None, min_length=1, max_length=120),
    department_id: int | None = Query(default=None, gt=0),
    is_active: bool | None = None,
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR, UserRole.MANAGER)),
):
    employees, total = EmployeeService(db).list(
        offset=offset,
        limit=limit,
        include_inactive=include_inactive,
        search=search,
        department_id=department_id,
        is_active=is_active,
    )
    response.headers["X-Total-Count"] = str(total)
    return employees


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int, db: DbSession, user: User = Depends(get_current_user)):
    employee = EmployeeService(db).get(employee_id)
    if user.role == UserRole.EMPLOYEE and user.employee_id != employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employees may only view their own profile")
    return employee


@router.patch("/{employee_id}", response_model=EmployeeRead)
def update_employee(
    employee_id: int,
    payload: EmployeeUpdate,
    db: DbSession,
    user: User = Depends(get_current_user),
    _: None = Depends(require_csrf),
):
    if user.role == UserRole.EMPLOYEE:
        if user.employee_id != employee_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employees may only update their own profile")
        allowed_fields = {"first_name", "last_name", "email", "skills"}
        if not payload.model_fields_set.issubset(allowed_fields):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employees may only update personal profile fields")
    elif user.role not in {UserRole.ADMIN, UserRole.HR}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
    return EmployeeService(db).update(employee_id, payload)


@router.delete("/{employee_id}", response_model=EmployeeRead)
def deactivate_employee(
    employee_id: int,
    db: DbSession,
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR)),
    __: None = Depends(require_csrf),
):
    return EmployeeService(db).deactivate(employee_id)
