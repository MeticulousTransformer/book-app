from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class ImageAssetBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    caption: str | None = None
    storage_path: str = Field(min_length=1, max_length=500)
    mime_type: str = Field(min_length=1, max_length=100)
    size_bytes: int = Field(ge=0)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    order_index: int = Field(default=0, ge=0)


class ImageAssetCreate(ImageAssetBase):
    world_id: int
    book_ids: list[int] = Field(default_factory=list)
    entry_ids: list[int] = Field(default_factory=list)
    character_ids: list[int] = Field(default_factory=list)
    place_ids: list[int] = Field(default_factory=list)
    event_ids: list[int] = Field(default_factory=list)
    faction_ids: list[int] = Field(default_factory=list)
    item_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)


class ImageAssetUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    caption: str | None = None
    storage_path: str | None = Field(default=None, min_length=1, max_length=500)
    mime_type: str | None = Field(default=None, min_length=1, max_length=100)
    size_bytes: int | None = Field(default=None, ge=0)
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)
    order_index: int | None = Field(default=None, ge=0)
    book_ids: list[int] | None = None
    entry_ids: list[int] | None = None
    character_ids: list[int] | None = None
    place_ids: list[int] | None = None
    event_ids: list[int] | None = None
    faction_ids: list[int] | None = None
    item_ids: list[int] | None = None
    tag_ids: list[int] | None = None


class ImageAssetRead(TimestampedReadModel, ImageAssetBase):
    world_id: int
    book_ids: list[int] = Field(default_factory=list)
    entry_ids: list[int] = Field(default_factory=list)
    character_ids: list[int] = Field(default_factory=list)
    place_ids: list[int] = Field(default_factory=list)
    event_ids: list[int] = Field(default_factory=list)
    faction_ids: list[int] = Field(default_factory=list)
    item_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)
    url: str | None = None
