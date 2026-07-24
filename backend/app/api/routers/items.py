from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_item_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item_service import ItemService

router = APIRouter(tags=["items"])


@router.get("/worlds/{world_id}/items", response_model=list[ItemRead])
def list_items(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: ItemService = Depends(get_item_service),
) -> list[ItemRead]:
    return service.list_by_world(world_id, name_contains=name_contains, tag_id=tag_id)


@router.post("/worlds/{world_id}/items", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(
    world_id: int,
    payload: ItemCreate,
    service: ItemService = Depends(get_item_service),
) -> ItemRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/items/reorder", response_model=ReorderResponse)
def reorder_items(
    world_id: int,
    payload: ReorderRequest,
    service: ItemService = Depends(get_item_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/items/{item_id}", response_model=ItemRead)
def get_item(
    item_id: int,
    service: ItemService = Depends(get_item_service),
) -> ItemRead:
    return service.get(item_id)


@router.patch("/items/{item_id}", response_model=ItemRead)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    service: ItemService = Depends(get_item_service),
) -> ItemRead:
    return service.update(item_id, payload)


@router.delete("/items/{item_id}", response_model=DeleteResponse)
def delete_item(
    item_id: int,
    force: bool = Query(default=False),
    service: ItemService = Depends(get_item_service),
) -> DeleteResponse:
    return service.delete(item_id, force=force)

