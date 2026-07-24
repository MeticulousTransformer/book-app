from fastapi import APIRouter

from app.api.routers import (
    books,
    characters,
    entries,
    events,
    factions,
    health,
    image_assets,
    items,
    main_sections,
    places,
    search,
    subsections,
    tags,
    worlds,
)

api_router = APIRouter()
api_router.include_router(worlds.router)
api_router.include_router(books.router)
api_router.include_router(main_sections.router)
api_router.include_router(subsections.router)
api_router.include_router(entries.router)
api_router.include_router(characters.router)
api_router.include_router(places.router)
api_router.include_router(events.router)
api_router.include_router(factions.router)
api_router.include_router(items.router)
api_router.include_router(image_assets.router)
api_router.include_router(tags.router)
api_router.include_router(search.router)
api_router.include_router(health.router)
