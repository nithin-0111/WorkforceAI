"""Employee skill persistence model."""

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class EmployeeSkill(Base):
    __tablename__ = "employee_skills"
    __table_args__ = (
        UniqueConstraint("employee_id", "skill_name", name="uq_employee_skill_name"),
        CheckConstraint("years_experience >= 0", name="nonnegative_years_experience"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id", ondelete="CASCADE"), index=True)
    skill_name: Mapped[str] = mapped_column(String(100), index=True)
    years_experience: Mapped[int] = mapped_column(default=0, nullable=False)

    employee: Mapped["Employee"] = relationship(back_populates="skills")
