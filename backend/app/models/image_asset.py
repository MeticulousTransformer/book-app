from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.links import (
    book_image_links,
    character_image_links,
    entry_image_links,
    event_image_links,
    faction_image_links,
    image_asset_tag_links,
    item_image_links,
    place_image_links,
)

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.character import Character
    from app.models.entry import Entry
    from app.models.event import Event
    from app.models.faction import Faction
    from app.models.item import Item
    from app.models.place import Place
    from app.models.tag import Tag
    from app.models.world import World


class ImageAsset(Base, TimestampMixin):
    __tablename__ = "image_assets"

    id: Mapped[int] = mapped_column(primary_key=True)
    world_id: Mapped[int] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    storage_path: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    world: Mapped["World"] = relationship(back_populates="image_assets")
    books: Mapped[list["Book"]] = relationship(
        secondary=book_image_links,
        back_populates="image_assets",
    )
    entries: Mapped[list["Entry"]] = relationship(
        secondary=entry_image_links,
        back_populates="image_assets",
    )
    characters: Mapped[list["Character"]] = relationship(
        secondary=character_image_links,
        back_populates="image_assets",
    )
    places: Mapped[list["Place"]] = relationship(
        secondary=place_image_links,
        back_populates="image_assets",
    )
    events: Mapped[list["Event"]] = relationship(
        secondary=event_image_links,
        back_populates="image_assets",
    )
    factions: Mapped[list["Faction"]] = relationship(
        secondary=faction_image_links,
        back_populates="image_assets",
    )
    items: Mapped[list["Item"]] = relationship(
        secondary=item_image_links,
        back_populates="image_assets",
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary=image_asset_tag_links,
        back_populates="image_assets",
    )
