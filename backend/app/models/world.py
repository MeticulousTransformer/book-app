from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.character import Character
    from app.models.event import Event
    from app.models.faction import Faction
    from app.models.image_asset import ImageAsset
    from app.models.item import Item
    from app.models.place import Place
    from app.models.tag import Tag


class World(Base, TimestampMixin):
    __tablename__ = "worlds"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    books: Mapped[list["Book"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Book.order_index",
    )
    characters: Mapped[list["Character"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Character.order_index",
    )
    places: Mapped[list["Place"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Place.order_index",
    )
    events: Mapped[list["Event"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Event.order_index",
    )
    factions: Mapped[list["Faction"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Faction.order_index",
    )
    items: Mapped[list["Item"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Item.order_index",
    )
    image_assets: Mapped[list["ImageAsset"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="ImageAsset.order_index",
    )
    tags: Mapped[list["Tag"]] = relationship(
        back_populates="world",
        cascade="all, delete-orphan",
        order_by="Tag.order_index",
    )

