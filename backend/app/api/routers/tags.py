from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_tag_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.tag import TagCreate, TagRead, TagUpdate
from app.services.tag_service import TagService

router = APIRouter(tags=["tags"])


@router.get("/worlds/{world_id}/tags", response_model=list[TagRead])
def list_tags(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    service: TagService = Depends(get_tag_service),
) -> list[TagRead]:
    return service.list_by_world(world_id, name_contains=name_contains)


@router.post("/worlds/{world_id}/tags", response_model=TagRead, status_code=status.HTTP_201_CREATED)
def create_tag(
    world_id: int,
    payload: TagCreate,
    service: TagService = Depends(get_tag_service),
) -> TagRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/tags/reorder", response_model=ReorderResponse)
def reorder_tags(
    world_id: int,
    payload: ReorderRequest,
    service: TagService = Depends(get_tag_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/tags/{tag_id}", response_model=TagRead)
def get_tag(
    tag_id: int,
    service: TagService = Depends(get_tag_service),
) -> TagRead:
    return service.get(tag_id)


@router.patch("/tags/{tag_id}", response_model=TagRead)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    service: TagService = Depends(get_tag_service),
) -> TagRead:
    return service.update(tag_id, payload)


@router.delete("/tags/{tag_id}", response_model=DeleteResponse)
def delete_tag(
    tag_id: int,
    force: bool = Query(default=False),
    service: TagService = Depends(get_tag_service),
) -> DeleteResponse:
    return service.delete(tag_id, force=force)

