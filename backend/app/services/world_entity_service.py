from collections.abc import Callable
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.image_asset import ImageAsset
from app.models.tag import Tag
from app.schemas.common import DeleteResponse, ReorderResponse
from app.services.utils import (
    apply_reorder,
    commit_or_409,
    ensure_world_exists,
    fetch_world_scoped_many,
    get_or_404,
    validate_parent_match,
)


class WorldEntityService:
    def __init__(
        self,
        db: Session,
        model: type[Any],
        label: str,
        serializer: Callable[[Any], Any],
    ) -> None:
        self.db = db
        self.model = model
        self.label = label
        self.serializer = serializer

    def list_by_world(
        self,
        world_id: int,
        name_contains: str | None = None,
        tag_id: int | None = None,
    ) -> list[Any]:
        ensure_world_exists(self.db, world_id)
        stmt = self._base_query().where(self.model.world_id == world_id)
        if name_contains:
            stmt = stmt.where(self.model.name.ilike(f"%{name_contains.strip()}%"))
        if tag_id is not None:
            stmt = stmt.where(self.model.tags.any(Tag.id == tag_id))
        stmt = stmt.order_by(self.model.order_index.asc(), self.model.id.asc())
        rows = self.db.execute(stmt).scalars().all()
        return [self.serializer(row) for row in rows]

    def create(self, world_id: int, payload: Any) -> Any:
        validate_parent_match("world", world_id, payload.world_id)
        ensure_world_exists(self.db, world_id)

        row = self.model(
            world_id=world_id,
            name=payload.name,
            summary=payload.summary,
            notes=payload.notes,
            order_index=payload.order_index,
        )
        row.image_assets = fetch_world_scoped_many(
            self.db,
            ImageAsset,
            payload.image_asset_ids,
            world_id,
            "image_asset_ids",
        )
        row.tags = fetch_world_scoped_many(self.db, Tag, payload.tag_ids, world_id, "tag_ids")

        self.db.add(row)
        commit_or_409(self.db, f"{self.label} could not be created.")
        self.db.refresh(row)
        return self.serializer(row)

    def get(self, entity_id: int) -> Any:
        stmt = self._base_query().where(self.model.id == entity_id)
        row = self.db.execute(stmt).scalars().first()
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.label} {entity_id} was not found.",
            )
        return self.serializer(row)

    def update(self, entity_id: int, payload: Any) -> Any:
        row = get_or_404(self.db, self.model, entity_id, self.label)
        updates = payload.model_dump(exclude_unset=True)

        image_asset_ids = updates.pop("image_asset_ids", None)
        tag_ids = updates.pop("tag_ids", None)

        for key, value in updates.items():
            setattr(row, key, value)

        if image_asset_ids is not None:
            row.image_assets = fetch_world_scoped_many(
                self.db,
                ImageAsset,
                image_asset_ids,
                row.world_id,
                "image_asset_ids",
            )
        if tag_ids is not None:
            row.tags = fetch_world_scoped_many(self.db, Tag, tag_ids, row.world_id, "tag_ids")

        commit_or_409(self.db, f"{self.label} could not be updated.")
        self.db.refresh(row)
        return self.serializer(row)

    def delete(self, entity_id: int, force: bool = False) -> DeleteResponse:
        row = get_or_404(self.db, self.model, entity_id, self.label)
        if row.entries and not force:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"{self.label} {entity_id} is linked to entries.",
                    "hint": "Use force=true to delete and remove links.",
                },
            )

        self.db.delete(row)
        self.db.commit()
        return DeleteResponse(id=entity_id)

    def reorder(self, world_id: int, ordered_ids: list[int]) -> ReorderResponse:
        ensure_world_exists(self.db, world_id)
        stmt = select(self.model).where(self.model.world_id == world_id).order_by(
            self.model.order_index.asc(),
            self.model.id.asc(),
        )
        rows = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(rows, ordered_ids, self.label)
        commit_or_409(self.db, f"{self.label} reorder failed.")
        return ReorderResponse(updated_count=updated_count)

    def _base_query(self) -> Any:
        stmt = select(self.model)
        if hasattr(self.model, "entries"):
            stmt = stmt.options(selectinload(self.model.entries))
        if hasattr(self.model, "image_assets"):
            stmt = stmt.options(selectinload(self.model.image_assets))
        if hasattr(self.model, "tags"):
            stmt = stmt.options(selectinload(self.model.tags))
        return stmt
