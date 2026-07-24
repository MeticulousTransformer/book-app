from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_health_service
from app.schemas.health import HealthStatus
from app.services.health_service import HealthService

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/", response_model=HealthStatus)
def health_check(
    db: Session = Depends(get_db),
    service: HealthService = Depends(get_health_service),
) -> HealthStatus:
    return service.check(db=db)

