from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.schemas.health import HealthStatus


class HealthService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def check(self, db: Session) -> HealthStatus:
        db.execute(text("SELECT 1"))
        return HealthStatus(
            status="ok",
            app_name=self.settings.app_name,
            version=self.settings.app_version,
            timestamp=datetime.now(timezone.utc),
            database="ok",
        )

