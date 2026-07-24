from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.links import (
    character_tag_links,
    entry_tag_links,
    event_tag_links,
    faction_tag_links,
    image_asset_tag_links,
    item_tag_links,
    place_tag_links,
)

if TYPE_CHECKING:
    from app.models.character import Character
    from app.models.entry import Entry
    from app.models.event import Event
    from app.models.faction import Faction
    from app.models.image_asset import ImageAsset
    from app.models.item import Item
    from app.models.place import Place
    from app.models.world import World


class Tag(Base, TimestampMixin):
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("world_id", "name", name="uq_tags_world_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    world_id: Mapped[int] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color: Mapped[str | None] = mapped_column(String(20), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    world: Mapped["World"] = relationship(back_populates="tags")
    entries: Mapped[list["Entry"]] = relationship(
        secondary=entry_tag_links,
        back_populates="tags",
    )
    characters: Mapped[list["Character"]] = relationship(
        secondary=character_tag_links,
        back_populates="tags",
    )
    places: Mapped[list["Place"]] = relationship(
        secondary=place_tag_links,
        back_populates="tags",
    )
    events: Mapped[list["Event"]] = relationship(
        secondary=event_tag_links,
        back_populates="tags",
    )
    factions: Mapped[list["Faction"]] = relationship(
        secondary=faction_tag_links,
        back_populates="tags",
    )
    items: Mapped[list["Item"]] = relationship(
        secondary=item_tag_links,
        back_populates="tags",
    )
    image_assets: Mapped[list["ImageAsset"]] = relationship(
        secondary=image_asset_tag_links,
        back_populates="tags",
    )

