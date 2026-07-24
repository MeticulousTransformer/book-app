from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class SubsectionBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    summary: str | None = None
    order_index: int = Field(default=0, ge=0)


class SubsectionCreate(SubsectionBase):
    main_section_id: int


class SubsectionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    summary: str | None = None
    order_index: int | None = Field(default=None, ge=0)


class SubsectionRead(TimestampedReadModel, SubsectionBase):
    main_section_id: int
