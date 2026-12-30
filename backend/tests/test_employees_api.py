"""Employee and department API tests."""

from app.models import Department, Employee, EmployeeSkill
from scripts.seed_data import seed


def create_department(db_session):
    department = Department(name="Engineering", description="Engineering group")
    db_session.add(department)
    db_session.commit()
    db_session.refresh(department)
    return department


def employee_payload(department_id: int, **overrides):
    payload = {
        "employee_number": "WAI-1001",
        "first_name": "Morgan",
        "last_name": "Rivera",
        "email": "morgan.rivera@example.com",
        "job_title": "Platform Engineer",
        "department_id": department_id,
        "hire_date": "2023-04-12",
        "skills": [{"skill_name": "Python", "years_experience": 5}],
    }
    payload.update(overrides)
    return payload


def test_employee_crud_and_soft_deactivation(client, db_session):
    department = create_department(db_session)

    created_response = client.post("/api/v1/employees", json=employee_payload(department.id))
    assert created_response.status_code == 201, created_response.text
    created = created_response.json()
    assert created["skills"][0]["skill_name"] == "Python"

    employee_id = created["id"]
    assert client.get(f"/api/v1/employees/{employee_id}").status_code == 200
    listed = client.get("/api/v1/employees").json()
    assert len(listed) == 1

    updated_response = client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"job_title": "Senior Platform Engineer", "skills": [{"skill_name": "Python", "years_experience": 6}]},
    )
    assert updated_response.status_code == 200
    assert updated_response.json()["job_title"] == "Senior Platform Engineer"
    assert updated_response.json()["skills"][0]["years_experience"] == 6

    deactivated_response = client.delete(f"/api/v1/employees/{employee_id}")
    assert deactivated_response.status_code == 200
    assert deactivated_response.json()["is_active"] is False
    assert client.get("/api/v1/employees").json() == []
    assert len(client.get("/api/v1/employees?include_inactive=true").json()) == 1


def test_employee_validation_and_not_found(client, db_session):
    department = create_department(db_session)
    invalid = employee_payload(department.id, email="not-an-email")
    assert client.post("/api/v1/employees", json=invalid).status_code == 422
    assert client.get("/api/v1/employees/999").status_code == 404
    assert client.patch("/api/v1/employees/999", json={"job_title": "Lead"}).status_code == 404
    assert client.delete("/api/v1/employees/999").status_code == 404


def test_employee_uniqueness_conflict(client, db_session):
    department = create_department(db_session)
    payload = employee_payload(department.id)
    first_response = client.post("/api/v1/employees", json=payload)
    assert first_response.status_code == 201, first_response.text
    duplicate = employee_payload(department.id, employee_number="WAI-1002")
    assert client.post("/api/v1/employees", json=duplicate).status_code == 409


def test_department_retrieval_includes_active_employee_count(client, db_session):
    department = create_department(db_session)
    db_session.add(Employee(
        employee_number="WAI-2001", first_name="Taylor", last_name="Park",
        email="taylor.park@example.com", job_title="Analyst", department_id=department.id,
        skills=[EmployeeSkill(skill_name="Planning", years_experience=2)],
    ))
    db_session.commit()

    response = client.get("/api/v1/departments")
    assert response.status_code == 200
    assert response.json()[0]["employee_count"] == 1
    assert client.get(f"/api/v1/departments/{department.id}").status_code == 200
    assert client.get("/api/v1/departments/999").status_code == 404


def test_employee_requires_active_department(client):
    response = client.post("/api/v1/employees", json=employee_payload(888))
    assert response.status_code == 422


def test_employee_skill_database_constraints(db_session):
    department = Department(name="Finance")
    db_session.add(department)
    db_session.flush()
    employee = Employee(
        employee_number="WAI-3001", first_name="Sam", last_name="Quinn",
        email="sam.quinn@example.com", job_title="Analyst", department_id=department.id,
        skills=[EmployeeSkill(skill_name="Planning", years_experience=-1)],
    )
    db_session.add(employee)
    import pytest
    from sqlalchemy.exc import IntegrityError

    with pytest.raises(IntegrityError):
        db_session.commit()


def test_seed_is_fictional_and_idempotent(db_session):
    assert seed(db_session) == 40
    assert seed(db_session) == 0
    assert db_session.query(Department).count() == 5
    assert db_session.query(Employee).count() == 40
    assert db_session.query(EmployeeSkill).count() == 80


def test_employee_directory_filters_and_total_header(client, db_session):
    engineering = create_department(db_session)
    sales = Department(name="Sales", description="Sales group")
    db_session.add(sales)
    db_session.flush()
    db_session.add_all([
        Employee(
            employee_number="DIR-001", first_name="Jordan", last_name="Wells",
            email="jordan.wells@example.com", job_title="Engineer", department_id=engineering.id,
        ),
        Employee(
            employee_number="DIR-002", first_name="Jordan", last_name="Stone",
            email="jordan.stone@example.com", job_title="Account Lead", department_id=sales.id,
            is_active=False,
        ),
    ])
    db_session.commit()

    active = client.get("/api/v1/employees?search=Jordan&department_id=1&is_active=true&limit=1")
    assert active.status_code == 200
    assert active.headers["x-total-count"] == "1"
    assert active.json()[0]["department_name"] == "Engineering"

    inactive = client.get("/api/v1/employees?search=Jordan&is_active=false&include_inactive=true")
    assert inactive.status_code == 200
    assert inactive.headers["x-total-count"] == "1"
    assert inactive.json()[0]["last_name"] == "Stone"
