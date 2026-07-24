from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class EntryBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str | None = None
    order_index: int = Field(default=0, ge=0)


class EntryCreate(EntryBase):
    subsection_id: int
    character_ids: list[int] = Field(default_factory=list)
    place_ids: list[int] = Field(default_factory=list)
    event_ids: list[int] = Field(default_factory=list)
    faction_ids: list[int] = Field(default_factory=list)
    item_ids: list[int] = Field(default_factory=list)
    image_asset_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)


class EntryUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = None
    order_index: int | None = Field(default=None, ge=0)
    character_ids: list[int] | None = None
    place_ids: list[int] | None = None
    event_ids: list[int] | None = None
    faction_ids: list[int] | None = None
    item_ids: list[int] | None = None
    image_asset_ids: list[int] | None = None
    tag_ids: list[int] | None = None


class EntryRead(TimestampedReadModel, EntryBase):
    subsection_id: int
    world_id: int
    character_ids: list[int] = Field(default_factory=list)
    place_ids: list[int] = Field(default_factory=list)
    event_ids: list[int] = Field(default_factory=list)
    faction_ids: list[int] = Field(default_factory=list)
    item_ids: list[int] = Field(default_factory=list)
    image_asset_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)
