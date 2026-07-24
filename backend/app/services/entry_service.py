from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.character import Character
from app.models.entry import Entry
from app.models.event import Event
from app.models.faction import Faction
from app.models.image_asset import ImageAsset
from app.models.item import Item
from app.models.main_section import MainSection
from app.models.place import Place
from app.models.subsection import Subsection
from app.models.tag import Tag
from app.schemas.common import DeleteResponse, ReorderResponse
from app.schemas.entry import EntryCreate, EntryRead, EntryUpdate
from app.services.serializers import entry_to_read
from app.services.utils import (
    apply_reorder,
    commit_or_409,
    fetch_world_scoped_many,
    validate_parent_match,
)


class EntryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_subsection(
        self,
        subsection_id: int,
        title_contains: str | None = None,
        tag_id: int | None = None,
    ) -> list[EntryRead]:
        self._get_subsection_or_404(subsection_id)

        stmt = (
            select(Entry)
            .options(
                joinedload(Entry.subsection).joinedload(Subsection.main_section).joinedload(MainSection.book),
                selectinload(Entry.characters),
                selectinload(Entry.places),
                selectinload(Entry.events),
                selectinload(Entry.factions),
                selectinload(Entry.items),
                selectinload(Entry.image_assets),
                selectinload(Entry.tags),
            )
            .where(Entry.subsection_id == subsection_id)
        )
        if title_contains:
            stmt = stmt.where(Entry.title.ilike(f"%{title_contains.strip()}%"))
        if tag_id is not None:
            stmt = stmt.where(Entry.tags.any(Tag.id == tag_id))
        stmt = stmt.order_by(Entry.order_index.asc(), Entry.id.asc())
        entries = self.db.execute(stmt).scalars().all()
        return [entry_to_read(entry) for entry in entries]

    def create(self, subsection_id: int, payload: EntryCreate) -> EntryRead:
        validate_parent_match("subsection", subsection_id, payload.subsection_id)
        subsection = self._get_subsection_or_404(subsection_id)
        world_id = subsection.main_section.book.world_id

        entry = Entry(
            subsection_id=subsection_id,
            title=payload.title,
            content=payload.content,
            order_index=payload.order_index,
        )
        self.db.add(entry)
        self._assign_relations(
            entry=entry,
            world_id=world_id,
            character_ids=payload.character_ids,
            place_ids=payload.place_ids,
            event_ids=payload.event_ids,
            faction_ids=payload.faction_ids,
            item_ids=payload.item_ids,
            image_asset_ids=payload.image_asset_ids,
            tag_ids=payload.tag_ids,
        )
        commit_or_409(self.db, "Entry could not be created.")
        created = self._get_entry_or_404(entry.id)
        return entry_to_read(created)

    def get(self, entry_id: int) -> EntryRead:
        entry = self._get_entry_or_404(entry_id)
        return entry_to_read(entry)

    def update(self, entry_id: int, payload: EntryUpdate) -> EntryRead:
        entry = self._get_entry_or_404(entry_id)
        world_id = entry.subsection.main_section.book.world_id
        updates = payload.model_dump(exclude_unset=True)

        relation_fields = {
            "character_ids",
            "place_ids",
            "event_ids",
            "faction_ids",
            "item_ids",
            "image_asset_ids",
            "tag_ids",
        }

        relation_updates = {key: updates.pop(key) for key in list(updates.keys()) if key in relation_fields}
        for key, value in updates.items():
            setattr(entry, key, value)

        self._assign_relations(
            entry=entry,
            world_id=world_id,
            character_ids=relation_updates.get("character_ids"),
            place_ids=relation_updates.get("place_ids"),
            event_ids=relation_updates.get("event_ids"),
            faction_ids=relation_updates.get("faction_ids"),
            item_ids=relation_updates.get("item_ids"),
            image_asset_ids=relation_updates.get("image_asset_ids"),
            tag_ids=relation_updates.get("tag_ids"),
        )

        commit_or_409(self.db, "Entry could not be updated.")
        updated = self._get_entry_or_404(entry_id)
        return entry_to_read(updated)

    def delete(self, entry_id: int) -> DeleteResponse:
        entry = self._get_entry_or_404(entry_id)
        self.db.delete(entry)
        self.db.commit()
        return DeleteResponse(id=entry_id)

    def reorder(self, subsection_id: int, ordered_ids: list[int]) -> ReorderResponse:
        self._get_subsection_or_404(subsection_id)
        stmt = select(Entry).where(Entry.subsection_id == subsection_id).order_by(Entry.order_index.asc(), Entry.id.asc())
        entries = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(entries, ordered_ids, "Entry")
        commit_or_409(self.db, "Entry reorder failed.")
        return ReorderResponse(updated_count=updated_count)

    def _assign_relations(
        self,
        entry: Entry,
        world_id: int,
        character_ids: list[int] | None = None,
        place_ids: list[int] | None = None,
        event_ids: list[int] | None = None,
        faction_ids: list[int] | None = None,
        item_ids: list[int] | None = None,
        image_asset_ids: list[int] | None = None,
        tag_ids: list[int] | None = None,
    ) -> None:
        if character_ids is not None:
            entry.characters = fetch_world_scoped_many(self.db, Character, character_ids, world_id, "character_ids")
        if place_ids is not None:
            entry.places = fetch_world_scoped_many(self.db, Place, place_ids, world_id, "place_ids")
        if event_ids is not None:
            entry.events = fetch_world_scoped_many(self.db, Event, event_ids, world_id, "event_ids")
        if faction_ids is not None:
            entry.factions = fetch_world_scoped_many(self.db, Faction, faction_ids, world_id, "faction_ids")
        if item_ids is not None:
            entry.items = fetch_world_scoped_many(self.db, Item, item_ids, world_id, "item_ids")
        if image_asset_ids is not None:
            entry.image_assets = fetch_world_scoped_many(
                self.db,
                ImageAsset,
                image_asset_ids,
                world_id,
                "image_asset_ids",
            )
        if tag_ids is not None:
            entry.tags = fetch_world_scoped_many(self.db, Tag, tag_ids, world_id, "tag_ids")

    def _get_subsection_or_404(self, subsection_id: int) -> Subsection:
        stmt = (
            select(Subsection)
            .options(joinedload(Subsection.main_section).joinedload(MainSection.book))
            .where(Subsection.id == subsection_id)
        )
        subsection = self.db.execute(stmt).scalars().first()
        if subsection is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subsection {subsection_id} was not found.",
            )
        return subsection

    def _get_entry_or_404(self, entry_id: int) -> Entry:
        stmt = (
            select(Entry)
            .options(
                joinedload(Entry.subsection).joinedload(Subsection.main_section).joinedload(MainSection.book),
                selectinload(Entry.characters),
                selectinload(Entry.places),
                selectinload(Entry.events),
                selectinload(Entry.factions),
                selectinload(Entry.items),
                selectinload(Entry.image_assets),
                selectinload(Entry.tags),
            )
            .where(Entry.id == entry_id)
        )
        entry = self.db.execute(stmt).scalars().first()
        if entry is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Entry {entry_id} was not found.",
            )
        return entry
