from collections.abc import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import get_db_session
from app.services.book_service import BookService
from app.services.character_service import CharacterService
from app.services.entry_service import EntryService
from app.services.event_service import EventService
from app.services.faction_service import FactionService
from app.services.health_service import HealthService
from app.services.image_asset_service import ImageAssetService
from app.services.item_service import ItemService
from app.services.main_section_service import MainSectionService
from app.services.place_service import PlaceService
from app.services.search_service import SearchService
from app.services.subsection_service import SubsectionService
from app.services.tag_service import TagService
from app.services.world_service import WorldService


def get_db() -> Generator[Session, None, None]:
    yield from get_db_session()


def get_health_service(settings: Settings = Depends(get_settings)) -> HealthService:
    return HealthService(settings=settings)


def get_world_service(db: Session = Depends(get_db)) -> WorldService:
    return WorldService(db=db)


def get_book_service(db: Session = Depends(get_db)) -> BookService:
    return BookService(db=db)


def get_main_section_service(db: Session = Depends(get_db)) -> MainSectionService:
    return MainSectionService(db=db)


def get_subsection_service(db: Session = Depends(get_db)) -> SubsectionService:
    return SubsectionService(db=db)


def get_entry_service(db: Session = Depends(get_db)) -> EntryService:
    return EntryService(db=db)


def get_character_service(db: Session = Depends(get_db)) -> CharacterService:
    return CharacterService(db=db)


def get_place_service(db: Session = Depends(get_db)) -> PlaceService:
    return PlaceService(db=db)


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(db=db)


def get_faction_service(db: Session = Depends(get_db)) -> FactionService:
    return FactionService(db=db)


def get_item_service(db: Session = Depends(get_db)) -> ItemService:
    return ItemService(db=db)


def get_tag_service(db: Session = Depends(get_db)) -> TagService:
    return TagService(db=db)


def get_search_service(db: Session = Depends(get_db)) -> SearchService:
    return SearchService(db=db)


def get_image_asset_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ImageAssetService:
    return ImageAssetService(db=db, settings=settings)
