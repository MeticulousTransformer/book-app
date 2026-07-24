from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_world_service
from app.schemas.common import DeleteResponse
from app.schemas.world import WorldCreate, WorldRead, WorldUpdate
from app.services.world_service import WorldService

router = APIRouter(tags=["worlds"])


@router.get("/worlds", response_model=list[WorldRead])
def list_worlds(
    name_contains: str | None = Query(default=None, min_length=1),
    service: WorldService = Depends(get_world_service),
) -> list[WorldRead]:
    return service.list(name_contains=name_contains)


@router.post("/worlds", response_model=WorldRead, status_code=status.HTTP_201_CREATED)
def create_world(
    payload: WorldCreate,
    service: WorldService = Depends(get_world_service),
) -> WorldRead:
    return service.create(payload)


@router.get("/worlds/{world_id}", response_model=WorldRead)
def get_world(
    world_id: int,
    service: WorldService = Depends(get_world_service),
) -> WorldRead:
    return service.get(world_id)


@router.patch("/worlds/{world_id}", response_model=WorldRead)
def update_world(
    world_id: int,
    payload: WorldUpdate,
    service: WorldService = Depends(get_world_service),
) -> WorldRead:
    return service.update(world_id, payload)


@router.delete("/worlds/{world_id}", response_model=DeleteResponse)
def delete_world(
    world_id: int,
    force: bool = Query(default=False),
    service: WorldService = Depends(get_world_service),
) -> DeleteResponse:
    return service.delete(world_id, force=force)

