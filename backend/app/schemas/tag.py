from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class TagBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    color: str | None = Field(default=None, max_length=20)
    order_index: int = Field(default=0, ge=0)


class TagCreate(TagBase):
    world_id: int


class TagUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    color: str | None = Field(default=None, max_length=20)
    order_index: int | None = Field(default=None, ge=0)


class TagRead(TimestampedReadModel, TagBase):
    world_id: int
