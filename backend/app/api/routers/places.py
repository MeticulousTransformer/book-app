from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_place_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.place import PlaceCreate, PlaceRead, PlaceUpdate
from app.services.place_service import PlaceService

router = APIRouter(tags=["places"])


@router.get("/worlds/{world_id}/places", response_model=list[PlaceRead])
def list_places(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: PlaceService = Depends(get_place_service),
) -> list[PlaceRead]:
    return service.list_by_world(world_id, name_contains=name_contains, tag_id=tag_id)


@router.post("/worlds/{world_id}/places", response_model=PlaceRead, status_code=status.HTTP_201_CREATED)
def create_place(
    world_id: int,
    payload: PlaceCreate,
    service: PlaceService = Depends(get_place_service),
) -> PlaceRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/places/reorder", response_model=ReorderResponse)
def reorder_places(
    world_id: int,
    payload: ReorderRequest,
    service: PlaceService = Depends(get_place_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/places/{place_id}", response_model=PlaceRead)
def get_place(
    place_id: int,
    service: PlaceService = Depends(get_place_service),
) -> PlaceRead:
    return service.get(place_id)


@router.patch("/places/{place_id}", response_model=PlaceRead)
def update_place(
    place_id: int,
    payload: PlaceUpdate,
    service: PlaceService = Depends(get_place_service),
) -> PlaceRead:
    return service.update(place_id, payload)


@router.delete("/places/{place_id}", response_model=DeleteResponse)
def delete_place(
    place_id: int,
    force: bool = Query(default=False),
    service: PlaceService = Depends(get_place_service),
) -> DeleteResponse:
    return service.delete(place_id, force=force)

