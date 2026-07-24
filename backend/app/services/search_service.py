from typing import Literal

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.book import Book
from app.models.character import Character
from app.models.entry import Entry
from app.models.event import Event
from app.models.faction import Faction
from app.models.item import Item
from app.models.main_section import MainSection
from app.models.place import Place
from app.models.subsection import Subsection
from app.models.tag import Tag
from app.models.world import World
from app.schemas.search import SearchResponse, SearchResultItem, SearchType

SupportedType = Literal[
    "world",
    "book",
    "main_section",
    "subsection",
    "entry",
    "character",
    "place",
    "event",
    "faction",
    "item",
    "tag",
]


class SearchService:
    DEFAULT_TYPES: tuple[SupportedType, ...] = (
        "world",
        "book",
        "main_section",
        "subsection",
        "entry",
        "character",
        "place",
        "event",
        "faction",
        "item",
        "tag",
    )

    def __init__(self, db: Session) -> None:
        self.db = db

    def search(
        self,
        query: str,
        world_id: int | None = None,
        book_id: int | None = None,
        types: list[SearchType] | None = None,
        limit: int = 50,
    ) -> SearchResponse:
        cleaned = query.strip()
        if not cleaned:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Query cannot be empty.")

        scoped_world_id = self._resolve_scoped_world_id(world_id=world_id, book_id=book_id)
        selected_types: tuple[SupportedType, ...] = tuple(types) if types else self.DEFAULT_TYPES
        term = f"%{cleaned}%"
        results: list[SearchResultItem] = []

        for resource_type in selected_types:
            remaining = limit - len(results)
            if remaining <= 0:
                break
            results.extend(
                self._search_by_type(
                    resource_type=resource_type,
                    term=term,
                    world_id=scoped_world_id,
                    book_id=book_id,
                    limit=remaining,
                )
            )

        return SearchResponse(query=cleaned, total=len(results), results=results)

    def _resolve_scoped_world_id(self, world_id: int | None, book_id: int | None) -> int | None:
        if book_id is None:
            return world_id

        book = self.db.execute(select(Book.id, Book.world_id).where(Book.id == book_id)).first()
        if book is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book {book_id} was not found.",
            )

        if world_id is not None and world_id != book.world_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="book_id does not belong to the provided world_id.",
            )
        return book.world_id

    def _search_by_type(
        self,
        resource_type: SupportedType,
        term: str,
        world_id: int | None,
        book_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        if resource_type == "world":
            return self._search_worlds(term, world_id, limit)
        if resource_type == "book":
            return self._search_books(term, world_id, book_id, limit)
        if resource_type == "main_section":
            return self._search_main_sections(term, world_id, book_id, limit)
        if resource_type == "subsection":
            return self._search_subsections(term, world_id, book_id, limit)
        if resource_type == "entry":
            return self._search_entries(term, world_id, book_id, limit)
        if resource_type == "character":
            return self._search_world_entities(Character, "character", term, world_id, limit)
        if resource_type == "place":
            return self._search_world_entities(Place, "place", term, world_id, limit)
        if resource_type == "event":
            return self._search_world_entities(Event, "event", term, world_id, limit)
        if resource_type == "faction":
            return self._search_world_entities(Faction, "faction", term, world_id, limit)
        if resource_type == "item":
            return self._search_world_entities(Item, "item", term, world_id, limit)
        return self._search_tags(term, world_id, limit)

    def _search_worlds(self, term: str, world_id: int | None, limit: int) -> list[SearchResultItem]:
        stmt = select(World).where(or_(World.name.ilike(term), World.description.ilike(term)))
        if world_id is not None:
            stmt = stmt.where(World.id == world_id)
        stmt = stmt.order_by(World.name.asc()).limit(limit)
        rows = self.db.execute(stmt).scalars().all()
        return [
            SearchResultItem(
                type="world",
                id=row.id,
                world_id=row.id,
                book_id=None,
                label=row.name,
                snippet=self._snippet(row.description),
            )
            for row in rows
        ]

    def _search_books(
        self,
        term: str,
        world_id: int | None,
        book_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        stmt = select(Book).where(or_(Book.title.ilike(term), Book.summary.ilike(term)))
        if world_id is not None:
            stmt = stmt.where(Book.world_id == world_id)
        if book_id is not None:
            stmt = stmt.where(Book.id == book_id)
        stmt = stmt.order_by(Book.order_index.asc(), Book.id.asc()).limit(limit)
        rows = self.db.execute(stmt).scalars().all()
        return [
            SearchResultItem(
                type="book",
                id=row.id,
                world_id=row.world_id,
                book_id=row.id,
                label=row.title,
                snippet=self._snippet(row.summary),
            )
            for row in rows
        ]

    def _search_main_sections(
        self,
        term: str,
        world_id: int | None,
        book_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        stmt = select(MainSection, Book.world_id).join(Book, MainSection.book_id == Book.id).where(
            or_(MainSection.title.ilike(term), MainSection.summary.ilike(term))
        )
        if world_id is not None:
            stmt = stmt.where(Book.world_id == world_id)
        if book_id is not None:
            stmt = stmt.where(Book.id == book_id)
        stmt = stmt.order_by(MainSection.order_index.asc(), MainSection.id.asc()).limit(limit)
        rows = self.db.execute(stmt).all()
        return [
            SearchResultItem(
                type="main_section",
                id=section.id,
                world_id=section_world_id,
                book_id=section.book_id,
                label=section.title,
                snippet=self._snippet(section.summary),
            )
            for section, section_world_id in rows
        ]

    def _search_subsections(
        self,
        term: str,
        world_id: int | None,
        book_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        stmt = (
            select(Subsection, Book.world_id, Book.id)
            .join(MainSection, Subsection.main_section_id == MainSection.id)
            .join(Book, MainSection.book_id == Book.id)
            .where(or_(Subsection.title.ilike(term), Subsection.summary.ilike(term)))
        )
        if world_id is not None:
            stmt = stmt.where(Book.world_id == world_id)
        if book_id is not None:
            stmt = stmt.where(Book.id == book_id)
        stmt = stmt.order_by(Subsection.order_index.asc(), Subsection.id.asc()).limit(limit)
        rows = self.db.execute(stmt).all()
        return [
            SearchResultItem(
                type="subsection",
                id=subsection.id,
                world_id=subsection_world_id,
                book_id=subsection_book_id,
                label=subsection.title,
                snippet=self._snippet(subsection.summary),
            )
            for subsection, subsection_world_id, subsection_book_id in rows
        ]

    def _search_entries(
        self,
        term: str,
        world_id: int | None,
        book_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        stmt = (
            select(Entry, Book.world_id, Book.id)
            .join(Subsection, Entry.subsection_id == Subsection.id)
            .join(MainSection, Subsection.main_section_id == MainSection.id)
            .join(Book, MainSection.book_id == Book.id)
            .where(or_(Entry.title.ilike(term), Entry.content.ilike(term)))
        )
        if world_id is not None:
            stmt = stmt.where(Book.world_id == world_id)
        if book_id is not None:
            stmt = stmt.where(Book.id == book_id)
        stmt = stmt.order_by(Entry.order_index.asc(), Entry.id.asc()).limit(limit)
        rows = self.db.execute(stmt).all()
        return [
            SearchResultItem(
                type="entry",
                id=entry.id,
                world_id=entry_world_id,
                book_id=entry_book_id,
                label=entry.title,
                snippet=self._snippet(entry.content),
            )
            for entry, entry_world_id, entry_book_id in rows
        ]

    def _search_world_entities(
        self,
        model: type[Character | Place | Event | Faction | Item],
        result_type: Literal["character", "place", "event", "faction", "item"],
        term: str,
        world_id: int | None,
        limit: int,
    ) -> list[SearchResultItem]:
        stmt = select(model).where(model.name.ilike(term))
        if world_id is not None:
            stmt = stmt.where(model.world_id == world_id)
        stmt = stmt.order_by(model.order_index.asc(), model.id.asc()).limit(limit)
        rows = self.db.execute(stmt).scalars().all()
        return [
            SearchResultItem(
                type=result_type,
                id=row.id,
                world_id=row.world_id,
                book_id=None,
                label=row.name,
                snippet=self._snippet(row.summary),
            )
            for row in rows
        ]

    def _search_tags(self, term: str, world_id: int | None, limit: int) -> list[SearchResultItem]:
        stmt = select(Tag).where(Tag.name.ilike(term))
        if world_id is not None:
            stmt = stmt.where(Tag.world_id == world_id)
        stmt = stmt.order_by(Tag.order_index.asc(), Tag.id.asc()).limit(limit)
        rows = self.db.execute(stmt).scalars().all()
        return [
            SearchResultItem(
                type="tag",
                id=row.id,
                world_id=row.world_id,
                book_id=None,
                label=row.name,
                snippet=row.color,
            )
            for row in rows
        ]

    @staticmethod
    def _snippet(value: str | None, max_length: int = 180) -> str | None:
        if not value:
            return None
        compact = " ".join(value.split())
        if len(compact) <= max_length:
            return compact
        return f"{compact[:max_length].rstrip()}..."
