from app.models.book import Book
from app.models.character import Character
from app.models.entry import Entry
from app.models.event import Event
from app.models.faction import Faction
from app.models.image_asset import ImageAsset
from app.models.item import Item
from app.models.main_section import MainSection
from app.models.place import Place
from app.models.subsection import Subsection
from app.models.tag import Tag
from app.models.world import World
from app.schemas.book import BookRead
from app.schemas.character import CharacterRead
from app.schemas.entry import EntryRead
from app.schemas.event import EventRead
from app.schemas.faction import FactionRead
from app.schemas.image_asset import ImageAssetRead
from app.schemas.item import ItemRead
from app.schemas.main_section import MainSectionRead
from app.schemas.place import PlaceRead
from app.schemas.subsection import SubsectionRead
from app.schemas.tag import TagRead
from app.schemas.world import WorldRead


def _sorted_ids(items: list[object]) -> list[int]:
    return sorted(getattr(item, "id") for item in items)


def world_to_read(world: World) -> WorldRead:
    return WorldRead.model_validate(world)


def book_to_read(book: Book) -> BookRead:
    return BookRead.model_validate(book)


def main_section_to_read(main_section: MainSection) -> MainSectionRead:
    return MainSectionRead.model_validate(main_section)


def subsection_to_read(subsection: Subsection) -> SubsectionRead:
    return SubsectionRead.model_validate(subsection)


def entry_to_read(entry: Entry) -> EntryRead:
    world_id = entry.subsection.main_section.book.world_id
    return EntryRead(
        id=entry.id,
        subsection_id=entry.subsection_id,
        world_id=world_id,
        title=entry.title,
        content=entry.content,
        order_index=entry.order_index,
        character_ids=_sorted_ids(entry.characters),
        place_ids=_sorted_ids(entry.places),
        event_ids=_sorted_ids(entry.events),
        faction_ids=_sorted_ids(entry.factions),
        item_ids=_sorted_ids(entry.items),
        image_asset_ids=_sorted_ids(entry.image_assets),
        tag_ids=_sorted_ids(entry.tags),
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


def character_to_read(character: Character) -> CharacterRead:
    return CharacterRead(
        id=character.id,
        world_id=character.world_id,
        name=character.name,
        summary=character.summary,
        notes=character.notes,
        order_index=character.order_index,
        entry_ids=_sorted_ids(character.entries),
        image_asset_ids=_sorted_ids(character.image_assets),
        tag_ids=_sorted_ids(character.tags),
        created_at=character.created_at,
        updated_at=character.updated_at,
    )


def place_to_read(place: Place) -> PlaceRead:
    return PlaceRead(
        id=place.id,
        world_id=place.world_id,
        name=place.name,
        summary=place.summary,
        notes=place.notes,
        order_index=place.order_index,
        entry_ids=_sorted_ids(place.entries),
        image_asset_ids=_sorted_ids(place.image_assets),
        tag_ids=_sorted_ids(place.tags),
        created_at=place.created_at,
        updated_at=place.updated_at,
    )


def event_to_read(event: Event) -> EventRead:
    return EventRead(
        id=event.id,
        world_id=event.world_id,
        name=event.name,
        summary=event.summary,
        notes=event.notes,
        order_index=event.order_index,
        entry_ids=_sorted_ids(event.entries),
        image_asset_ids=_sorted_ids(event.image_assets),
        tag_ids=_sorted_ids(event.tags),
        created_at=event.created_at,
        updated_at=event.updated_at,
    )


def faction_to_read(faction: Faction) -> FactionRead:
    return FactionRead(
        id=faction.id,
        world_id=faction.world_id,
        name=faction.name,
        summary=faction.summary,
        notes=faction.notes,
        order_index=faction.order_index,
        entry_ids=_sorted_ids(faction.entries),
        image_asset_ids=_sorted_ids(faction.image_assets),
        tag_ids=_sorted_ids(faction.tags),
        created_at=faction.created_at,
        updated_at=faction.updated_at,
    )


def item_to_read(item: Item) -> ItemRead:
    return ItemRead(
        id=item.id,
        world_id=item.world_id,
        name=item.name,
        summary=item.summary,
        notes=item.notes,
        order_index=item.order_index,
        entry_ids=_sorted_ids(item.entries),
        image_asset_ids=_sorted_ids(item.image_assets),
        tag_ids=_sorted_ids(item.tags),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def tag_to_read(tag: Tag) -> TagRead:
    return TagRead.model_validate(tag)


def image_asset_to_read(image_asset: ImageAsset, base_url: str = "/uploads") -> ImageAssetRead:
    normalized_base = base_url.rstrip("/")
    if not normalized_base:
        normalized_base = "/uploads"
    normalized_path = image_asset.storage_path.lstrip("/")
    return ImageAssetRead(
        id=image_asset.id,
        world_id=image_asset.world_id,
        title=image_asset.title,
        caption=image_asset.caption,
        storage_path=image_asset.storage_path,
        mime_type=image_asset.mime_type,
        size_bytes=image_asset.size_bytes,
        width=image_asset.width,
        height=image_asset.height,
        order_index=image_asset.order_index,
        book_ids=_sorted_ids(image_asset.books),
        entry_ids=_sorted_ids(image_asset.entries),
        character_ids=_sorted_ids(image_asset.characters),
        place_ids=_sorted_ids(image_asset.places),
        event_ids=_sorted_ids(image_asset.events),
        faction_ids=_sorted_ids(image_asset.factions),
        item_ids=_sorted_ids(image_asset.items),
        tag_ids=_sorted_ids(image_asset.tags),
        url=f"{normalized_base}/{normalized_path}",
        created_at=image_asset.created_at,
        updated_at=image_asset.updated_at,
    )
