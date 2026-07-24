from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class FactionBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    summary: str | None = None
    notes: str | None = None
    order_index: int = Field(default=0, ge=0)


class FactionCreate(FactionBase):
    world_id: int
    image_asset_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)


class FactionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    summary: str | None = None
    notes: str | None = None
    order_index: int | None = Field(default=None, ge=0)
    image_asset_ids: list[int] | None = None
    tag_ids: list[int] | None = None


class FactionRead(TimestampedReadModel, FactionBase):
    world_id: int
    entry_ids: list[int] = Field(default_factory=list)
    image_asset_ids: list[int] = Field(default_factory=list)
    tag_ids: list[int] = Field(default_factory=list)
