from pydantic import BaseModel, Field

from app.schemas.common import TimestampedReadModel


class WorldBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None


class WorldCreate(WorldBase):
    pass


class WorldUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None


class WorldRead(TimestampedReadModel, WorldBase):
    pass

