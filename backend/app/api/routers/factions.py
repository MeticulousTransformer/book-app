from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_faction_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.faction import FactionCreate, FactionRead, FactionUpdate
from app.services.faction_service import FactionService

router = APIRouter(tags=["factions"])


@router.get("/worlds/{world_id}/factions", response_model=list[FactionRead])
def list_factions(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: FactionService = Depends(get_faction_service),
) -> list[FactionRead]:
    return service.list_by_world(world_id, name_contains=name_contains, tag_id=tag_id)


@router.post("/worlds/{world_id}/factions", response_model=FactionRead, status_code=status.HTTP_201_CREATED)
def create_faction(
    world_id: int,
    payload: FactionCreate,
    service: FactionService = Depends(get_faction_service),
) -> FactionRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/factions/reorder", response_model=ReorderResponse)
def reorder_factions(
    world_id: int,
    payload: ReorderRequest,
    service: FactionService = Depends(get_faction_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/factions/{faction_id}", response_model=FactionRead)
def get_faction(
    faction_id: int,
    service: FactionService = Depends(get_faction_service),
) -> FactionRead:
    return service.get(faction_id)


@router.patch("/factions/{faction_id}", response_model=FactionRead)
def update_faction(
    faction_id: int,
    payload: FactionUpdate,
    service: FactionService = Depends(get_faction_service),
) -> FactionRead:
    return service.update(faction_id, payload)


@router.delete("/factions/{faction_id}", response_model=DeleteResponse)
def delete_faction(
    faction_id: int,
    force: bool = Query(default=False),
    service: FactionService = Depends(get_faction_service),
) -> DeleteResponse:
    return service.delete(faction_id, force=force)

