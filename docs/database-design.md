# Database design

Milestone 2 uses PostgreSQL. SQLAlchemy 2.x models and Alembic migrations define the schema. Docker Compose stores database files in the named `workforceai_postgres_data` volume.

## Tables

### `departments`

- Integer primary key
- Unique, indexed name (up to 100 characters)
- Optional description and active flag
- One-to-many relationship to employees

### `employees`

- Integer primary key
- Unique indexed employee number and email
- First name, last name (indexed), job title, optional hire date, active flag
- Required indexed department foreign key with `ON DELETE RESTRICT`
- Created/updated timestamps
- One-to-many skills relationship with delete-orphan behavior

### `employee_skills`

- Integer primary key
- Employee foreign key with `ON DELETE CASCADE`
- Skill name and nonnegative years of experience
- Unique `(employee_id, skill_name)` constraint and indexes on employee and skill

### `users` (Milestone 3A)

- Integer primary key and unique indexed email
- Argon2 password hash only; plaintext credentials are never stored
- Role constrained to `ADMIN`, `HR`, `MANAGER`, or `EMPLOYEE`
- Active flag and created/updated timestamps
- Optional unique `employee_id` foreign key with `ON DELETE SET NULL`; a linked employee has at most one login

Only directory and work profile fields are stored. No home address, personal phone, birth date, or compensation is part of this schema. Employee deletion through the API is soft deactivation.

## Migration and seed data

Revision `0001_initial_schema` creates the workforce tables. Revision `0002_users_auth` adds only `users` and its relationship to `employees`; it does not rewrite or delete existing workforce records. Run `python -m alembic upgrade head` from `backend/`. `python -m scripts.seed_data` inserts 5 fictional departments and 40 fictional employees with skills; repeated runs skip existing employee numbers.

Database credentials come from environment variables. No production credentials or default passwords are embedded in the models or migration.
