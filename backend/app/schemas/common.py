from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class TimestampedReadModel(BaseModel):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeleteResponse(BaseModel):
    status: Literal["deleted"] = "deleted"
    id: int


class ReorderRequest(BaseModel):
    ordered_ids: list[int]


class ReorderResponse(BaseModel):
    status: Literal["ok"] = "ok"
    updated_count: int
