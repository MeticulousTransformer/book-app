from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_subsection_service
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.schemas.subsection import SubsectionCreate, SubsectionRead, SubsectionUpdate
from app.services.subsection_service import SubsectionService

router = APIRouter(tags=["subsections"])


@router.get("/main-sections/{main_section_id}/subsections", response_model=list[SubsectionRead])
def list_subsections(
    main_section_id: int,
    title_contains: str | None = Query(default=None, min_length=1),
    service: SubsectionService = Depends(get_subsection_service),
) -> list[SubsectionRead]:
    return service.list_by_main_section(main_section_id, title_contains=title_contains)


@router.post("/main-sections/{main_section_id}/subsections", response_model=SubsectionRead, status_code=status.HTTP_201_CREATED)
def create_subsection(
    main_section_id: int,
    payload: SubsectionCreate,
    service: SubsectionService = Depends(get_subsection_service),
) -> SubsectionRead:
    return service.create(main_section_id, payload)


@router.patch("/main-sections/{main_section_id}/subsections/reorder", response_model=ReorderResponse)
def reorder_subsections(
    main_section_id: int,
    payload: ReorderRequest,
    service: SubsectionService = Depends(get_subsection_service),
) -> ReorderResponse:
    return service.reorder(main_section_id, payload.ordered_ids)


@router.get("/subsections/{subsection_id}", response_model=SubsectionRead)
def get_subsection(
    subsection_id: int,
    service: SubsectionService = Depends(get_subsection_service),
) -> SubsectionRead:
    return service.get(subsection_id)


@router.patch("/subsections/{subsection_id}", response_model=SubsectionRead)
def update_subsection(
    subsection_id: int,
    payload: SubsectionUpdate,
    service: SubsectionService = Depends(get_subsection_service),
) -> SubsectionRead:
    return service.update(subsection_id, payload)


@router.delete("/subsections/{subsection_id}", response_model=DeleteResponse)
def delete_subsection(
    subsection_id: int,
    force: bool = Query(default=False),
    service: SubsectionService = Depends(get_subsection_service),
) -> DeleteResponse:
    return service.delete(subsection_id, force=force)

