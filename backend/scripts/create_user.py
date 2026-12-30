"""Interactively provision a WorkforceAI account without exposing a password in shell history."""

import argparse
from getpass import getpass

from pydantic import TypeAdapter, EmailStr, ValidationError
from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User, UserRole


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--email", required=True)
    parser.add_argument("--role", choices=[role.value for role in UserRole], required=True)
    parser.add_argument("--employee-id", type=int)
    args = parser.parse_args()
    if args.role == UserRole.EMPLOYEE.value and args.employee_id is None:
        parser.error("EMPLOYEE accounts require --employee-id for own-profile access")
    try:
        email = str(TypeAdapter(EmailStr).validate_python(args.email)).lower()
    except ValidationError as exc:
        parser.error(f"invalid email: {exc}")
    password = getpass("Password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")
    if len(password) < 12 or password != confirmation:
        parser.error("passwords must match and contain at least 12 characters")

    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.email == email)) is not None:
            parser.error("a user with that email already exists")
        if args.employee_id is not None and db.scalar(select(User.id).where(User.employee_id == args.employee_id)) is not None:
            parser.error("that employee already has a login")
        user = User(email=email, password_hash=hash_password(password), role=UserRole(args.role), employee_id=args.employee_id)
        db.add(user)
        db.commit()
        print(f"Created {user.role.value} account for {user.email} (user id {user.id}).")


if __name__ == "__main__":
    main()
