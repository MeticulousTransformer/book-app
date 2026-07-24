from sqlalchemy import Column, ForeignKey, Table

from app.models.base import Base

entry_character_links = Table(
    "entry_character_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("character_id", ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True),
)

entry_place_links = Table(
    "entry_place_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("place_id", ForeignKey("places.id", ondelete="CASCADE"), primary_key=True),
)

entry_event_links = Table(
    "entry_event_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("event_id", ForeignKey("events.id", ondelete="CASCADE"), primary_key=True),
)

entry_faction_links = Table(
    "entry_faction_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("faction_id", ForeignKey("factions.id", ondelete="CASCADE"), primary_key=True),
)

entry_item_links = Table(
    "entry_item_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("item_id", ForeignKey("items.id", ondelete="CASCADE"), primary_key=True),
)

entry_image_links = Table(
    "entry_image_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

book_image_links = Table(
    "book_image_links",
    Base.metadata,
    Column("book_id", ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

character_image_links = Table(
    "character_image_links",
    Base.metadata,
    Column("character_id", ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

place_image_links = Table(
    "place_image_links",
    Base.metadata,
    Column("place_id", ForeignKey("places.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

event_image_links = Table(
    "event_image_links",
    Base.metadata,
    Column("event_id", ForeignKey("events.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

faction_image_links = Table(
    "faction_image_links",
    Base.metadata,
    Column("faction_id", ForeignKey("factions.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

item_image_links = Table(
    "item_image_links",
    Base.metadata,
    Column("item_id", ForeignKey("items.id", ondelete="CASCADE"), primary_key=True),
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
)

entry_tag_links = Table(
    "entry_tag_links",
    Base.metadata,
    Column("entry_id", ForeignKey("entries.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

character_tag_links = Table(
    "character_tag_links",
    Base.metadata,
    Column("character_id", ForeignKey("characters.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

place_tag_links = Table(
    "place_tag_links",
    Base.metadata,
    Column("place_id", ForeignKey("places.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

event_tag_links = Table(
    "event_tag_links",
    Base.metadata,
    Column("event_id", ForeignKey("events.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

faction_tag_links = Table(
    "faction_tag_links",
    Base.metadata,
    Column("faction_id", ForeignKey("factions.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

item_tag_links = Table(
    "item_tag_links",
    Base.metadata,
    Column("item_id", ForeignKey("items.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

image_asset_tag_links = Table(
    "image_asset_tag_links",
    Base.metadata,
    Column("image_asset_id", ForeignKey("image_assets.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)
