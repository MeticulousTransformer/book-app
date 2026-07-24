from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status

from app.api.deps import get_image_asset_service
from app.schemas.common import DeleteResponse
from app.schemas.image_asset import ImageAssetRead
from app.services.image_asset_service import ImageAssetService

router = APIRouter(tags=["image-assets"])


@router.get("/worlds/{world_id}/image-assets", response_model=list[ImageAssetRead])
def list_image_assets(
    world_id: int,
    title_contains: str | None = Query(default=None, min_length=1),
    book_id: int | None = Query(default=None),
    entry_id: int | None = Query(default=None),
    character_id: int | None = Query(default=None),
    place_id: int | None = Query(default=None),
    event_id: int | None = Query(default=None),
    service: ImageAssetService = Depends(get_image_asset_service),
) -> list[ImageAssetRead]:
    return service.list_by_world(
        world_id=world_id,
        title_contains=title_contains,
        book_id=book_id,
        entry_id=entry_id,
        character_id=character_id,
        place_id=place_id,
        event_id=event_id,
    )


@router.get("/image-assets/{image_asset_id}", response_model=ImageAssetRead)
def get_image_asset(
    image_asset_id: int,
    service: ImageAssetService = Depends(get_image_asset_service),
) -> ImageAssetRead:
    return service.get(image_asset_id)


@router.post(
    "/worlds/{world_id}/image-assets/upload",
    response_model=ImageAssetRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_image_asset(
    world_id: int,
    file: Annotated[UploadFile, File(...)],
    title: Annotated[str | None, Form()] = None,
    caption: Annotated[str | None, Form()] = None,
    book_ids: Annotated[list[int] | None, Form()] = None,
    entry_ids: Annotated[list[int] | None, Form()] = None,
    character_ids: Annotated[list[int] | None, Form()] = None,
    place_ids: Annotated[list[int] | None, Form()] = None,
    event_ids: Annotated[list[int] | None, Form()] = None,
    service: ImageAssetService = Depends(get_image_asset_service),
) -> ImageAssetRead:
    return await service.upload(
        world_id=world_id,
        file=file,
        title=title,
        caption=caption,
        book_ids=book_ids,
        entry_ids=entry_ids,
        character_ids=character_ids,
        place_ids=place_ids,
        event_ids=event_ids,
    )


@router.delete("/image-assets/{image_asset_id}", response_model=DeleteResponse)
def delete_image_asset(
    image_asset_id: int,
    force: bool = Query(default=False),
    service: ImageAssetService = Depends(get_image_asset_service),
) -> DeleteResponse:
    return service.delete(image_asset_id, force=force)

