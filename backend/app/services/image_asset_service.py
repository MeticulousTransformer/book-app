from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.config import Settings
from app.core.storage import ensure_uploads_dir
from app.models.book import Book
from app.models.character import Character
from app.models.entry import Entry
from app.models.event import Event
from app.models.image_asset import ImageAsset
from app.models.main_section import MainSection
from app.models.place import Place
from app.models.subsection import Subsection
from app.schemas.common import DeleteResponse
from app.schemas.image_asset import ImageAssetRead
from app.services.image_storage_service import remove_upload_file, save_upload_file
from app.services.serializers import image_asset_to_read
from app.services.utils import ensure_unique_ids, ensure_world_exists, fetch_world_scoped_many


class ImageAssetService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.uploads_root = ensure_uploads_dir(settings)
        self.max_size_bytes = settings.max_upload_size_mb * 1024 * 1024

    def list_by_world(
        self,
        world_id: int,
        title_contains: str | None = None,
        book_id: int | None = None,
        entry_id: int | None = None,
        character_id: int | None = None,
        place_id: int | None = None,
        event_id: int | None = None,
    ) -> list[ImageAssetRead]:
        ensure_world_exists(self.db, world_id)
        stmt = self._base_query().where(ImageAsset.world_id == world_id)

        if title_contains:
            stmt = stmt.where(ImageAsset.title.ilike(f"%{title_contains.strip()}%"))
        if book_id is not None:
            stmt = stmt.where(ImageAsset.books.any(Book.id == book_id))
        if entry_id is not None:
            stmt = stmt.where(ImageAsset.entries.any(Entry.id == entry_id))
        if character_id is not None:
            stmt = stmt.where(ImageAsset.characters.any(Character.id == character_id))
        if place_id is not None:
            stmt = stmt.where(ImageAsset.places.any(Place.id == place_id))
        if event_id is not None:
            stmt = stmt.where(ImageAsset.events.any(Event.id == event_id))

        stmt = stmt.order_by(ImageAsset.order_index.asc(), ImageAsset.id.asc())
        rows = self.db.execute(stmt).scalars().all()
        return [image_asset_to_read(row, base_url=self.settings.static_uploads_url) for row in rows]

    def get(self, image_asset_id: int) -> ImageAssetRead:
        image_asset = self._get_image_asset_or_404(image_asset_id)
        return image_asset_to_read(image_asset, base_url=self.settings.static_uploads_url)

    async def upload(
        self,
        world_id: int,
        file: UploadFile,
        title: str | None = None,
        caption: str | None = None,
        book_ids: list[int] | None = None,
        entry_ids: list[int] | None = None,
        character_ids: list[int] | None = None,
        place_ids: list[int] | None = None,
        event_ids: list[int] | None = None,
    ) -> ImageAssetRead:
        ensure_world_exists(self.db, world_id)

        stored = await save_upload_file(
            upload_file=file,
            uploads_root=self.uploads_root,
            world_id=world_id,
            max_size_bytes=self.max_size_bytes,
        )

        resolved_title = (title or "").strip() or Path(file.filename or "image").stem or "image"
        next_order_index = self._get_next_order_index(world_id)

        image_asset = ImageAsset(
            world_id=world_id,
            title=resolved_title,
            caption=caption,
            storage_path=stored.storage_path,
            mime_type=stored.mime_type,
            size_bytes=stored.size_bytes,
            width=None,
            height=None,
            order_index=next_order_index,
        )

        image_asset.books = fetch_world_scoped_many(self.db, Book, book_ids or [], world_id, "book_ids")
        image_asset.entries = self._fetch_entries_by_world(entry_ids or [], world_id)
        image_asset.characters = fetch_world_scoped_many(
            self.db,
            Character,
            character_ids or [],
            world_id,
            "character_ids",
        )
        image_asset.places = fetch_world_scoped_many(self.db, Place, place_ids or [], world_id, "place_ids")
        image_asset.events = fetch_world_scoped_many(self.db, Event, event_ids or [], world_id, "event_ids")

        self.db.add(image_asset)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            remove_upload_file(self.uploads_root, stored.storage_path)
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Image metadata could not be saved.",
            ) from exc

        created = self._get_image_asset_or_404(image_asset.id)
        return image_asset_to_read(created, base_url=self.settings.static_uploads_url)

    def delete(self, image_asset_id: int, force: bool = False) -> DeleteResponse:
        image_asset = self._get_image_asset_or_404(image_asset_id)
        linked_targets = {
            "books": bool(image_asset.books),
            "entries": bool(image_asset.entries),
            "characters": bool(image_asset.characters),
            "places": bool(image_asset.places),
            "events": bool(image_asset.events),
        }
        has_links = any(linked_targets.values())
        if has_links and not force:
            blocking = [name for name, present in linked_targets.items() if present]
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"ImageAsset {image_asset_id} is associated with other records.",
                    "associations": blocking,
                    "hint": "Use force=true to delete and remove associations.",
                },
            )

        remove_upload_file(self.uploads_root, image_asset.storage_path)
        self.db.delete(image_asset)
        self.db.commit()
        return DeleteResponse(id=image_asset_id)

    def _base_query(self):
        return select(ImageAsset).options(
            selectinload(ImageAsset.books),
            selectinload(ImageAsset.entries),
            selectinload(ImageAsset.characters),
            selectinload(ImageAsset.places),
            selectinload(ImageAsset.events),
            selectinload(ImageAsset.factions),
            selectinload(ImageAsset.items),
            selectinload(ImageAsset.tags),
        )

    def _get_next_order_index(self, world_id: int) -> int:
        max_order = self.db.execute(
            select(func.max(ImageAsset.order_index)).where(ImageAsset.world_id == world_id)
        ).scalar_one()
        return 0 if max_order is None else int(max_order) + 1

    def _fetch_entries_by_world(self, entry_ids: list[int], world_id: int) -> list[Entry]:
        if not entry_ids:
            return []
        ensure_unique_ids(entry_ids, "entry_ids")
        stmt = (
            select(Entry)
            .join(Subsection, Entry.subsection_id == Subsection.id)
            .join(MainSection, Subsection.main_section_id == MainSection.id)
            .join(Book, MainSection.book_id == Book.id)
            .where(Entry.id.in_(entry_ids), Book.world_id == world_id)
        )
        rows = self.db.execute(stmt).scalars().all()
        by_id = {row.id: row for row in rows}
        missing = [entry_id for entry_id in entry_ids if entry_id not in by_id]
        if missing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"entry_ids not found in world {world_id}: {missing}",
            )
        return [by_id[entry_id] for entry_id in entry_ids]

    def _get_image_asset_or_404(self, image_asset_id: int) -> ImageAsset:
        stmt = self._base_query().where(ImageAsset.id == image_asset_id)
        image_asset = self.db.execute(stmt).scalars().first()
        if image_asset is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"ImageAsset {image_asset_id} was not found.",
            )
        return image_asset

