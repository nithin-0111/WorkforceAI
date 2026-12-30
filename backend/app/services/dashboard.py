"""Dashboard aggregation service."""

from sqlalchemy.orm import Session

from app.repositories.dashboard import DashboardRepository


class DashboardService:
    def __init__(self, db: Session):
        self.repository = DashboardRepository(db)

    def summary(self) -> dict:
        return self.repository.summary()
