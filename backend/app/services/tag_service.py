from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tag import Tag
from app.schemas.common import DeleteResponse, ReorderResponse
from app.schemas.tag import TagCreate, TagRead, TagUpdate
from app.services.serializers import tag_to_read
from app.services.utils import (
    apply_reorder,
    commit_or_409,
    ensure_world_exists,
    get_or_404,
    validate_parent_match,
)


class TagService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_world(self, world_id: int, name_contains: str | None = None) -> list[TagRead]:
        ensure_world_exists(self.db, world_id)
        stmt = select(Tag).where(Tag.world_id == world_id)
        if name_contains:
            stmt = stmt.where(Tag.name.ilike(f"%{name_contains.strip()}%"))
        stmt = stmt.order_by(Tag.order_index.asc(), Tag.id.asc())
        tags = self.db.execute(stmt).scalars().all()
        return [tag_to_read(tag) for tag in tags]

    def create(self, world_id: int, payload: TagCreate) -> TagRead:
        validate_parent_match("world", world_id, payload.world_id)
        ensure_world_exists(self.db, world_id)
        tag = Tag(
            world_id=world_id,
            name=payload.name,
            color=payload.color,
            order_index=payload.order_index,
        )
        self.db.add(tag)
        commit_or_409(self.db, "Tag could not be created (duplicate name in world).")
        self.db.refresh(tag)
        return tag_to_read(tag)

    def get(self, tag_id: int) -> TagRead:
        tag = get_or_404(self.db, Tag, tag_id, "Tag")
        return tag_to_read(tag)

    def update(self, tag_id: int, payload: TagUpdate) -> TagRead:
        tag = get_or_404(self.db, Tag, tag_id, "Tag")
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            setattr(tag, key, value)
        commit_or_409(self.db, "Tag could not be updated.")
        self.db.refresh(tag)
        return tag_to_read(tag)

    def delete(self, tag_id: int, force: bool = False) -> DeleteResponse:
        tag = get_or_404(self.db, Tag, tag_id, "Tag")
        linked = any(
            [
                bool(tag.entries),
                bool(tag.characters),
                bool(tag.places),
                bool(tag.events),
                bool(tag.factions),
                bool(tag.items),
                bool(tag.image_assets),
            ]
        )
        if linked and not force:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": f"Tag {tag_id} is used by existing records.",
                    "hint": "Use force=true to remove the tag from linked records and delete it.",
                },
            )

        self.db.delete(tag)
        self.db.commit()
        return DeleteResponse(id=tag_id)

    def reorder(self, world_id: int, ordered_ids: list[int]) -> ReorderResponse:
        ensure_world_exists(self.db, world_id)
        stmt = select(Tag).where(Tag.world_id == world_id).order_by(Tag.order_index.asc(), Tag.id.asc())
        tags = self.db.execute(stmt).scalars().all()
        updated_count = apply_reorder(tags, ordered_ids, "Tag")
        commit_or_409(self.db, "Tag reorder failed.")
        return ReorderResponse(updated_count=updated_count)

