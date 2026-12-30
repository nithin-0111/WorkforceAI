"""Authentication, cookie, and role authorization tests."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest
from app.core.config import get_settings
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models import Department, Employee
from app.models.user import User, UserRole


def csrf(client) -> str:
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    return response.json()["csrf_token"]


def add_user(db_session, *, email: str, role: UserRole, employee_id: int | None = None, active: bool = True) -> User:
    user = User(
        email=email,
        password_hash=hash_password("correct-horse-battery-staple"),
        role=role,
        employee_id=employee_id,
        is_active=active,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def login(client, email: str, password: str = "correct-horse-battery-staple"):
    token = csrf(client)
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
        headers={"X-CSRF-Token": token},
    )


def test_password_hashing_and_verification():
    password = "strong-password-not-stored"
    encoded = hash_password(password)
    assert encoded != password
    assert password not in encoded
    assert verify_password(password, encoded)
    assert not verify_password("incorrect", encoded)


def test_jwt_validation_and_expiration():
    token, _ = create_access_token(42)
    assert decode_access_token(token) == 42

    secret = get_settings().jwt_secret.get_secret_value()
    expired = jwt.encode(
        {
            "sub": "42",
            "iss": "workforceai",
            "iat": datetime.now(timezone.utc) - timedelta(minutes=5),
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
            "jti": "expired-test-token",
        },
        secret,
        algorithm="HS256",
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(expired)

    invalid_signature = jwt.encode(
        {"sub": "42", "iss": "workforceai", "exp": datetime.now(timezone.utc) + timedelta(minutes=1)},
        "different-secret-with-more-than-32-characters",
        algorithm="HS256",
    )
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(invalid_signature)


def test_successful_login_cookie_current_user_and_logout(anonymous_client, db_session):
    add_user(db_session, email="login@example.com", role=UserRole.HR)
    response = login(anonymous_client, "login@example.com")
    assert response.status_code == 200
    assert response.json()["role"] == "HR"
    assert "password_hash" not in response.json()
    assert "access_token" not in response.json()
    set_cookie = response.headers["set-cookie"].lower()
    assert "httponly" in set_cookie
    assert "samesite=lax" in set_cookie
    assert "path=/" in set_cookie

    me = anonymous_client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "login@example.com"

    token = csrf(anonymous_client)
    logout_response = anonymous_client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": token})
    assert logout_response.status_code == 204
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401


def test_invalid_login_and_missing_or_invalid_csrf(anonymous_client, db_session):
    add_user(db_session, email="invalid@example.com", role=UserRole.EMPLOYEE)
    assert anonymous_client.get("/api/v1/auth/me").status_code == 401
    assert anonymous_client.get("/api/v1/employees").status_code == 401
    assert anonymous_client.post("/api/v1/employees").status_code == 401
    assert anonymous_client.post(
        "/api/v1/auth/login", json={"email": "invalid@example.com", "password": "wrong-password"}
    ).status_code == 403

    token = csrf(anonymous_client)
    wrong_password = anonymous_client.post(
        "/api/v1/auth/login",
        json={"email": "invalid@example.com", "password": "wrong-password"},
        headers={"X-CSRF-Token": token},
    )
    assert wrong_password.status_code == 401

    correct_password = anonymous_client.post(
        "/api/v1/auth/login",
        json={"email": "invalid@example.com", "password": "correct-horse-battery-staple"},
        headers={"X-CSRF-Token": "not-the-cookie-token"},
    )
    assert correct_password.status_code == 403


def test_employee_role_is_limited_to_own_profile(anonymous_client, db_session):
    department = Department(name="People")
    db_session.add(department)
    db_session.flush()
    employee = Employee(
        employee_number="AUTH-001",
        first_name="Rowan",
        last_name="Lee",
        email="rowan.lee@example.com",
        job_title="Coordinator",
        department_id=department.id,
    )
    other = Employee(
        employee_number="AUTH-002",
        first_name="Jamie",
        last_name="Kim",
        email="jamie.kim@example.com",
        job_title="Analyst",
        department_id=department.id,
    )
    db_session.add_all([employee, other])
    db_session.flush()
    add_user(db_session, email="rowan.user@example.com", role=UserRole.EMPLOYEE, employee_id=employee.id)
    response = login(anonymous_client, "rowan.user@example.com")
    assert response.status_code == 200

    assert anonymous_client.get(f"/api/v1/employees/{employee.id}").status_code == 200
    assert anonymous_client.get(f"/api/v1/employees/{other.id}").status_code == 403
    assert anonymous_client.get("/api/v1/employees").status_code == 403
    assert anonymous_client.get("/api/v1/departments").status_code == 403
    token = csrf(anonymous_client)
    self_update = anonymous_client.patch(
        f"/api/v1/employees/{employee.id}",
        json={"first_name": "Rory"},
        headers={"X-CSRF-Token": token},
    )
    assert self_update.status_code == 200
    forbidden_update = anonymous_client.patch(
        f"/api/v1/employees/{employee.id}",
        json={"job_title": "Director"},
        headers={"X-CSRF-Token": token},
    )
    assert forbidden_update.status_code == 403


def test_manager_reads_workforce_but_cannot_mutate(anonymous_client, db_session):
    department = Department(name="Operations")
    db_session.add(department)
    db_session.commit()
    add_user(db_session, email="manager@example.com", role=UserRole.MANAGER)
    assert login(anonymous_client, "manager@example.com").status_code == 200
    assert anonymous_client.get("/api/v1/departments").status_code == 200
    assert anonymous_client.get("/api/v1/employees").status_code == 200
    token = csrf(anonymous_client)
    create = anonymous_client.post(
        "/api/v1/employees",
        json={
            "employee_number": "NOPE-001",
            "first_name": "Test",
            "last_name": "Person",
            "email": "test.person@example.com",
            "job_title": "Analyst",
            "department_id": department.id,
        },
        headers={"X-CSRF-Token": token},
    )
    assert create.status_code == 403


def test_hr_can_manage_employees(anonymous_client, db_session):
    department = Department(name="People Operations")
    db_session.add(department)
    db_session.commit()
    add_user(db_session, email="hr@example.com", role=UserRole.HR)
    assert login(anonymous_client, "hr@example.com").status_code == 200
    token = csrf(anonymous_client)
    response = anonymous_client.post(
        "/api/v1/employees",
        json={
            "employee_number": "HR-001",
            "first_name": "Alex",
            "last_name": "Morgan",
            "email": "alex.morgan@example.com",
            "job_title": "People Partner",
            "department_id": department.id,
        },
        headers={"X-CSRF-Token": token},
    )
    assert response.status_code == 201


def test_dashboard_summary_uses_database_aggregates(client, db_session):
    engineering = Department(name="Engineering")
    support = Department(name="Support")
    db_session.add_all([engineering, support])
    db_session.flush()
    db_session.add_all([
        Employee(
            employee_number="DASH-001", first_name="Cameron", last_name="Vale",
            email="cameron.vale@example.com", job_title="Engineer", department_id=engineering.id,
        ),
        Employee(
            employee_number="DASH-002", first_name="Robin", last_name="Shaw",
            email="robin.shaw@example.com", job_title="Support Specialist", department_id=support.id,
            is_active=False,
        ),
    ])
    db_session.commit()

    response = client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["total_employees"] == 2
    assert body["active_employees"] == 1
    assert body["department_count"] == 2
    assert {row["department_name"]: row["employee_count"] for row in body["distribution_by_department"]} == {
        "Engineering": 1,
        "Support": 0,
    }
    assert len(body["recent_employees"]) == 2
    assert all(item["department_name"] for item in body["recent_employees"])


def test_dashboard_requires_managerial_role(anonymous_client):
    assert anonymous_client.get("/api/v1/dashboard/summary").status_code == 401
