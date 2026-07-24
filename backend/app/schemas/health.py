from datetime import datetime

from pydantic import BaseModel


class HealthStatus(BaseModel):
    status: str
    app_name: str
    version: str
    timestamp: datetime
    database: str

