"""Employee API routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services.employees import EmployeeService

router = APIRouter(prefix="/employees", tags=["employees"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: DbSession):
    return EmployeeService(db).create(payload)


@router.get("", response_model=list[EmployeeRead])
def list_employees(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    include_inactive: bool = False,
):
    return EmployeeService(db).list(offset=offset, limit=limit, include_inactive=include_inactive)


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: int, db: DbSession):
    return EmployeeService(db).get(employee_id)


@router.patch("/{employee_id}", response_model=EmployeeRead)
def update_employee(employee_id: int, payload: EmployeeUpdate, db: DbSession):
    return EmployeeService(db).update(employee_id, payload)


@router.delete("/{employee_id}", response_model=EmployeeRead)
def deactivate_employee(employee_id: int, db: DbSession):
    return EmployeeService(db).deactivate(employee_id)
