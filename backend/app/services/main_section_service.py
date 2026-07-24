from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.main_section import MainSection
from app.schemas.common import DeleteResponse, ReorderResponse
from app.schemas.main_section import MainSectionCreate, MainSectionRead, MainSectionUpdate
from app.services.serializers import main_section_to_read
from app.services.utils import apply_reorder, commit_or_409, get_or_404, validate_parent_match


class MainSectionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_book(self, book_id: int, title_contains: str | None = None) -> list[MainSectionRead]:
        get_or_404(self.db, Book, book_id, "Book")
        stmt = select(MainSection).where(MainSection.book_id == book_id)
        if title_contains:
            stmt = stmt.where(MainSection.title.ilike(f"%{title_contains.strip()}%"))
        stmt = stmt.order_by(MainSection.order_index.asc(), MainSection.id.asc())
        rows = self.db.execute(stmt).scalars().all()
        return [main_section_to_read(row) for row in rows]

    def create(self, book_id: int, payload: MainSectionCreate) -> MainSectionRead:
        validate_parent_match("book", book_id, payload.book_id)
        get_or_404(self.db, Book, book_id, "Book")
        section = MainSection(
            book_id=book_id,
            title=payload.title,
            summary=payload.summary,
            order_index=payload.order_index,
        )
        self.db.add(section)
        commit_or_409(self.db, "Main section could not be created.")
        self.db.refresh(section)
        return main_section_to_read(section)

    def get(self, main_section_id: int) -> MainSectionRead:
        section = get_or_404(self.db, MainSection, main_section_id, "Main section")
        return main_section_to_read(section)

    def update(self, main_section_id: int, payload: MainSectionUpdate) -> MainSectionRead:
        section = get_or_404(self.db, MainSection, main_section_id, "Main section")
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            setattr(section, key, value)

        commit_or_409(self.db, "Main section could not be updated.")
        self.db.refresh(section)
        return main_section_to_read(section)

    def delete(self, main_section_id: int, force: bool = False) -> DeleteResponse:
        section = get_or_404(self.db, MainSection, main_section_id, "Main section")
        if section.subsections and not force:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"Main section {main_section_id} contains subsections.",
                    "hint": "Use force=true to cascade delete subsections and entries.",
                },
            )

        self.db.delete(section)
        self.db.commit()
        return DeleteResponse(id=main_section_id)

    def reorder(self, book_id: int, ordered_ids: list[int]) -> ReorderResponse:
        get_or_404(self.db, Book, book_id, "Book")
        stmt = select(MainSection).where(MainSection.book_id == book_id).order_by(
            MainSection.order_index.asc(),
            MainSection.id.asc(),
        )
        sections = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(sections, ordered_ids, "Main section")
        commit_or_409(self.db, "Main section reorder failed.")
        return ReorderResponse(updated_count=updated_count)

