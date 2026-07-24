from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_main_section_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.main_section import MainSectionCreate, MainSectionRead, MainSectionUpdate
from app.services.main_section_service import MainSectionService

router = APIRouter(tags=["main-sections"])


@router.get("/books/{book_id}/main-sections", response_model=list[MainSectionRead])
def list_main_sections(
    book_id: int,
    title_contains: str | None = Query(default=None, min_length=1),
    service: MainSectionService = Depends(get_main_section_service),
) -> list[MainSectionRead]:
    return service.list_by_book(book_id, title_contains=title_contains)


@router.post("/books/{book_id}/main-sections", response_model=MainSectionRead, status_code=status.HTTP_201_CREATED)
def create_main_section(
    book_id: int,
    payload: MainSectionCreate,
    service: MainSectionService = Depends(get_main_section_service),
) -> MainSectionRead:
    return service.create(book_id, payload)


@router.patch("/books/{book_id}/main-sections/reorder", response_model=ReorderResponse)
def reorder_main_sections(
    book_id: int,
    payload: ReorderRequest,
    service: MainSectionService = Depends(get_main_section_service),
) -> ReorderResponse:
    return service.reorder(book_id, payload.ordered_ids)


@router.get("/main-sections/{main_section_id}", response_model=MainSectionRead)
def get_main_section(
    main_section_id: int,
    service: MainSectionService = Depends(get_main_section_service),
) -> MainSectionRead:
    return service.get(main_section_id)


@router.patch("/main-sections/{main_section_id}", response_model=MainSectionRead)
def update_main_section(
    main_section_id: int,
    payload: MainSectionUpdate,
    service: MainSectionService = Depends(get_main_section_service),
) -> MainSectionRead:
    return service.update(main_section_id, payload)


@router.delete("/main-sections/{main_section_id}", response_model=DeleteResponse)
def delete_main_section(
    main_section_id: int,
    force: bool = Query(default=False),
    service: MainSectionService = Depends(get_main_section_service),
) -> DeleteResponse:
    return service.delete(main_section_id, force=force)

