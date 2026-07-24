from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_character_service
from app.schemas.character import CharacterCreate, CharacterRead, CharacterUpdate
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.services.character_service import CharacterService

router = APIRouter(tags=["characters"])


@router.get("/worlds/{world_id}/characters", response_model=list[CharacterRead])
def list_characters(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: CharacterService = Depends(get_character_service),
) -> list[CharacterRead]:
    return service.list_by_world(world_id, name_contains=name_contains, tag_id=tag_id)


@router.post("/worlds/{world_id}/characters", response_model=CharacterRead, status_code=status.HTTP_201_CREATED)
def create_character(
    world_id: int,
    payload: CharacterCreate,
    service: CharacterService = Depends(get_character_service),
) -> CharacterRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/characters/reorder", response_model=ReorderResponse)
def reorder_characters(
    world_id: int,
    payload: ReorderRequest,
    service: CharacterService = Depends(get_character_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/characters/{character_id}", response_model=CharacterRead)
def get_character(
    character_id: int,
    service: CharacterService = Depends(get_character_service),
) -> CharacterRead:
    return service.get(character_id)


@router.patch("/characters/{character_id}", response_model=CharacterRead)
def update_character(
    character_id: int,
    payload: CharacterUpdate,
    service: CharacterService = Depends(get_character_service),
) -> CharacterRead:
    return service.update(character_id, payload)


@router.delete("/characters/{character_id}", response_model=DeleteResponse)
def delete_character(
    character_id: int,
    force: bool = Query(default=False),
    service: CharacterService = Depends(get_character_service),
) -> DeleteResponse:
    return service.delete(character_id, force=force)

