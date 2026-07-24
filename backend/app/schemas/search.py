from typing import Literal

from pydantic import BaseModel


SearchType = Literal[
    "world",
    "book",
    "main_section",
    "subsection",
    "entry",
    "character",
    "place",
    "event",
    "faction",
    "item",
    "tag",
]


class SearchResultItem(BaseModel):
    type: SearchType
    id: int
    world_id: int | None = None
    book_id: int | None = None
    label: str
    snippet: str | None = None


class SearchResponse(BaseModel):
    query: str
    total: int
    results: list[SearchResultItem]
