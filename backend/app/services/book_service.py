from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.schemas.book import BookCreate, BookRead, BookUpdate
from app.schemas.common import DeleteResponse, ReorderResponse
from app.services.serializers import book_to_read
from app.services.utils import (
    apply_reorder,
    commit_or_409,
    ensure_world_exists,
    get_or_404,
    validate_parent_match,
)


class BookService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_world(self, world_id: int, title_contains: str | None = None) -> list[BookRead]:
        ensure_world_exists(self.db, world_id)
        stmt = select(Book).where(Book.world_id == world_id)
        if title_contains:
            stmt = stmt.where(Book.title.ilike(f"%{title_contains.strip()}%"))
        stmt = stmt.order_by(Book.order_index.asc(), Book.id.asc())
        books = self.db.execute(stmt).scalars().all()
        return [book_to_read(book) for book in books]

    def create(self, world_id: int, payload: BookCreate) -> BookRead:
        validate_parent_match("world", world_id, payload.world_id)
        ensure_world_exists(self.db, world_id)

        book = Book(
            world_id=world_id,
            title=payload.title,
            summary=payload.summary,
            order_index=payload.order_index,
        )
        self.db.add(book)
        commit_or_409(self.db, "Book could not be created.")
        self.db.refresh(book)
        return book_to_read(book)

    def get(self, book_id: int) -> BookRead:
        book = get_or_404(self.db, Book, book_id, "Book")
        return book_to_read(book)

    def update(self, book_id: int, payload: BookUpdate) -> BookRead:
        book = get_or_404(self.db, Book, book_id, "Book")
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            setattr(book, key, value)

        commit_or_409(self.db, "Book could not be updated.")
        self.db.refresh(book)
        return book_to_read(book)

    def delete(self, book_id: int, force: bool = False) -> DeleteResponse:
        book = get_or_404(self.db, Book, book_id, "Book")
        if book.main_sections and not force:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"Book {book_id} contains main sections.",
                    "hint": "Use force=true to cascade delete sections and entries.",
                },
            )

        self.db.delete(book)
        self.db.commit()
        return DeleteResponse(id=book_id)

    def reorder(self, world_id: int, ordered_ids: list[int]) -> ReorderResponse:
        ensure_world_exists(self.db, world_id)
        stmt = select(Book).where(Book.world_id == world_id).order_by(Book.order_index.asc(), Book.id.asc())
        books = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(books, ordered_ids, "Book")
        commit_or_409(self.db, "Book reorder failed.")
        return ReorderResponse(updated_count=updated_count)

