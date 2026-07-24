from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_entry_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.entry import EntryCreate, EntryRead, EntryUpdate
from app.services.entry_service import EntryService

router = APIRouter(tags=["entries"])


@router.get("/subsections/{subsection_id}/entries", response_model=list[EntryRead])
def list_entries(
    subsection_id: int,
    title_contains: str | None = Query(default=None, min_length=1),
    tag_id: int | None = Query(default=None),
    service: EntryService = Depends(get_entry_service),
) -> list[EntryRead]:
    return service.list_by_subsection(subsection_id, title_contains=title_contains, tag_id=tag_id)


@router.post("/subsections/{subsection_id}/entries", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
def create_entry(
    subsection_id: int,
    payload: EntryCreate,
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    return service.create(subsection_id, payload)


@router.patch("/subsections/{subsection_id}/entries/reorder", response_model=ReorderResponse)
def reorder_entries(
    subsection_id: int,
    payload: ReorderRequest,
    service: EntryService = Depends(get_entry_service),
) -> ReorderResponse:
    return service.reorder(subsection_id, payload.ordered_ids)


@router.get("/entries/{entry_id}", response_model=EntryRead)
def get_entry(
    entry_id: int,
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    return service.get(entry_id)


@router.patch("/entries/{entry_id}", response_model=EntryRead)
def update_entry(
    entry_id: int,
    payload: EntryUpdate,
    service: EntryService = Depends(get_entry_service),
) -> EntryRead:
    return service.update(entry_id, payload)


@router.delete("/entries/{entry_id}", response_model=DeleteResponse)
def delete_entry(
    entry_id: int,
    service: EntryService = Depends(get_entry_service),
) -> DeleteResponse:
    return service.delete(entry_id)

