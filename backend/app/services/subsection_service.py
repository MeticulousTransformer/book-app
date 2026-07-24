from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.main_section import MainSection
from app.models.subsection import Subsection
from app.schemas.common import DeleteResponse, ReorderResponse
from app.schemas.subsection import SubsectionCreate, SubsectionRead, SubsectionUpdate
from app.services.serializers import subsection_to_read
from app.services.utils import apply_reorder, commit_or_409, get_or_404, validate_parent_match


class SubsectionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_main_section(self, main_section_id: int, title_contains: str | None = None) -> list[SubsectionRead]:
        get_or_404(self.db, MainSection, main_section_id, "Main section")
        stmt = select(Subsection).where(Subsection.main_section_id == main_section_id)
        if title_contains:
            stmt = stmt.where(Subsection.title.ilike(f"%{title_contains.strip()}%"))
        stmt = stmt.order_by(Subsection.order_index.asc(), Subsection.id.asc())
        rows = self.db.execute(stmt).scalars().all()
        return [subsection_to_read(row) for row in rows]

    def create(self, main_section_id: int, payload: SubsectionCreate) -> SubsectionRead:
        validate_parent_match("main_section", main_section_id, payload.main_section_id)
        get_or_404(self.db, MainSection, main_section_id, "Main section")
        subsection = Subsection(
            main_section_id=main_section_id,
            title=payload.title,
            summary=payload.summary,
            order_index=payload.order_index,
        )
        self.db.add(subsection)
        commit_or_409(self.db, "Subsection could not be created.")
        self.db.refresh(subsection)
        return subsection_to_read(subsection)

    def get(self, subsection_id: int) -> SubsectionRead:
        subsection = get_or_404(self.db, Subsection, subsection_id, "Subsection")
        return subsection_to_read(subsection)

    def update(self, subsection_id: int, payload: SubsectionUpdate) -> SubsectionRead:
        subsection = get_or_404(self.db, Subsection, subsection_id, "Subsection")
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            setattr(subsection, key, value)

        commit_or_409(self.db, "Subsection could not be updated.")
        self.db.refresh(subsection)
        return subsection_to_read(subsection)

    def delete(self, subsection_id: int, force: bool = False) -> DeleteResponse:
        subsection = get_or_404(self.db, Subsection, subsection_id, "Subsection")
        if subsection.entries and not force:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"Subsection {subsection_id} contains entries.",
                    "hint": "Use force=true to delete subsection with entries.",
                },
            )

        self.db.delete(subsection)
        self.db.commit()
        return DeleteResponse(id=subsection_id)

    def reorder(self, main_section_id: int, ordered_ids: list[int]) -> ReorderResponse:
        get_or_404(self.db, MainSection, main_section_id, "Main section")
        stmt = select(Subsection).where(Subsection.main_section_id == main_section_id).order_by(
            Subsection.order_index.asc(),
            Subsection.id.asc(),
        )
        rows = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(rows, ordered_ids, "Subsection")
        commit_or_409(self.db, "Subsection reorder failed.")
        return ReorderResponse(updated_count=updated_count)

