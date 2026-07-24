from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_event_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.event import EventCreate, EventRead, EventUpdate
from app.services.event_service import EventService

router = APIRouter(tags=["events"])


@router.get("/worlds/{world_id}/events", response_model=list[EventRead])
def list_events(
    world_id: int,
    name_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: EventService = Depends(get_event_service),
) -> list[EventRead]:
    return service.list_by_world(world_id, name_contains=name_contains, tag_id=tag_id)


@router.post("/worlds/{world_id}/events", response_model=EventRead, status_code=status.HTTP_201_CREATED)
def create_event(
    world_id: int,
    payload: EventCreate,
    service: EventService = Depends(get_event_service),
) -> EventRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/events/reorder", response_model=ReorderResponse)
def reorder_events(
    world_id: int,
    payload: ReorderRequest,
    service: EventService = Depends(get_event_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/events/{event_id}", response_model=EventRead)
def get_event(
    event_id: int,
    service: EventService = Depends(get_event_service),
) -> EventRead:
    return service.get(event_id)


@router.patch("/events/{event_id}", response_model=EventRead)
def update_event(
    event_id: int,
    payload: EventUpdate,
    service: EventService = Depends(get_event_service),
) -> EventRead:
    return service.update(event_id, payload)


@router.delete("/events/{event_id}", response_model=DeleteResponse)
def delete_event(
    event_id: int,
    force: bool = Query(default=False),
    service: EventService = Depends(get_event_service),
) -> DeleteResponse:
    return service.delete(event_id, force=force)

