"""Insert deterministic fictional departments, employees, and skills."""

from datetime import date
from sqlalchemy.orm import Session

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Department, Employee, EmployeeSkill

DEPARTMENTS = [
    ("Engineering", "Product engineering and platform"),
    ("Product", "Product management and design"),
    ("People Operations", "People programs and operations"),
    ("Finance", "Financial planning and operations"),
    ("Customer Success", "Customer enablement and support"),
]
FIRST_NAMES = ["Alex", "Avery", "Blake", "Casey", "Drew", "Emery", "Finley", "Gray", "Harper", "Indigo"]
LAST_NAMES = ["Arden", "Bennett", "Chen", "Dawson", "Ellis", "Flores", "Gupta", "Hayes", "Ibrahim", "Jones"]
TITLES = ["Associate", "Specialist", "Analyst", "Coordinator", "Manager", "Senior Specialist", "Lead", "Engineer"]
SKILLS = [["Python", "PostgreSQL"], ["Research", "Roadmapping"], ["Recruiting", "HR Operations"], ["Forecasting", "Excel"], ["Support", "Customer Training"]]


def seed(db: Session | None = None) -> int:
    """Insert any missing seed employees and return the inserted count."""
    if db is not None:
        return _seed_session(db)
    with SessionLocal() as session:
        return _seed_session(session)


def _seed_session(db: Session) -> int:
    departments = {}
    for name, description in DEPARTMENTS:
        department = db.scalar(select(Department).where(Department.name == name))
        if department is None:
            department = Department(name=name, description=description)
            db.add(department)
            db.flush()
        departments[name] = department

    created = 0
    for index in range(40):
        employee_number = f"WAI-{index + 1:04d}"
        if db.scalar(select(Employee.id).where(Employee.employee_number == employee_number)) is not None:
            continue
        department_index = index % len(DEPARTMENTS)
        first = FIRST_NAMES[index % len(FIRST_NAMES)]
        last = LAST_NAMES[(index // len(FIRST_NAMES) + index) % len(LAST_NAMES)]
        employee = Employee(
            employee_number=employee_number,
            first_name=first,
            last_name=last,
            email=f"{employee_number.lower()}@example.com",
            job_title=f"{TITLES[index % len(TITLES)]} {DEPARTMENTS[department_index][0]}",
            department_id=departments[DEPARTMENTS[department_index][0]].id,
            hire_date=date(2019 + index % 7, 1 + index % 12, 1 + index % 27),
            skills=[EmployeeSkill(skill_name=name, years_experience=1 + (index % 8)) for name in SKILLS[department_index]],
        )
        db.add(employee)
        created += 1
    db.commit()
    return created


if __name__ == "__main__":
    print(f"Seed complete; inserted {seed()} employees.")
