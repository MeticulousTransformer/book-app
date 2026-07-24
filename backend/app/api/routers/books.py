from fastapi import APIRouter, Depends, Query, status

from app.api.deps import get_book_service
from app.schemas.book import BookCreate, BookRead, BookUpdate
from app.schemas.common import DeleteResponse, ReorderRequest, ReorderResponse
from app.services.book_service import BookService

router = APIRouter(tags=["books"])


@router.get("/worlds/{world_id}/books", response_model=list[BookRead])
def list_books(
    world_id: int,
    title_contains: str | None = Query(default=None, min_length=1),
    service: BookService = Depends(get_book_service),
) -> list[BookRead]:
    return service.list_by_world(world_id, title_contains=title_contains)


@router.post("/worlds/{world_id}/books", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(
    world_id: int,
    payload: BookCreate,
    service: BookService = Depends(get_book_service),
) -> BookRead:
    return service.create(world_id, payload)


@router.patch("/worlds/{world_id}/books/reorder", response_model=ReorderResponse)
def reorder_books(
    world_id: int,
    payload: ReorderRequest,
    service: BookService = Depends(get_book_service),
) -> ReorderResponse:
    return service.reorder(world_id, payload.ordered_ids)


@router.get("/books/{book_id}", response_model=BookRead)
def get_book(
    book_id: int,
    service: BookService = Depends(get_book_service),
) -> BookRead:
    return service.get(book_id)


@router.patch("/books/{book_id}", response_model=BookRead)
def update_book(
    book_id: int,
    payload: BookUpdate,
    service: BookService = Depends(get_book_service),
) -> BookRead:
    return service.update(book_id, payload)


@router.delete("/books/{book_id}", response_model=DeleteResponse)
def delete_book(
    book_id: int,
    force: bool = Query(default=False),
    service: BookService = Depends(get_book_service),
) -> DeleteResponse:
    return service.delete(book_id, force=force)

