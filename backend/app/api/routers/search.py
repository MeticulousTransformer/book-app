from fastapi import APIRouter, Depends, Query

from app.api.deps import get_search_service
from app.schemas.search import SearchResponse, SearchType
from app.services.search_service import SearchService

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(min_length=1),
    world_id: int | None = Query(default=None),
    book_id: int | None = Query(default=None),
    types: list[SearchType] | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    service: SearchService = Depends(get_search_service),
) -> SearchResponse:
    return service.search(query=q, world_id=world_id, book_id=book_id, types=types, limit=limit)
