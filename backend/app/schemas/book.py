from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str | None = None
    order_index: int = Field(default=0, ge=0)


class BookCreate(BookBase):
    world_id: int


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    summary: str | None = None
    order_index: int | None = Field(default=None, ge=0)


class BookRead(TimestampedReadModel, BookBase):
    world_id: int
