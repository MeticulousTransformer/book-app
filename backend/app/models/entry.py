from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.links import (
    entry_character_links,
    entry_event_links,
    entry_faction_links,
    entry_image_links,
    entry_item_links,
    entry_place_links,
    entry_tag_links,
)

if TYPE_CHECKING:
    from app.models.character import Character
    from app.models.event import Event
    from app.models.faction import Faction
    from app.models.image_asset import ImageAsset
    from app.models.item import Item
    from app.models.place import Place
    from app.models.subsection import Subsection
    from app.models.tag import Tag


class Entry(Base, TimestampMixin):
    __tablename__ = "entries"
    __table_args__ = (
        UniqueConstraint("subsection_id", "order_index", name="uq_entries_subsection_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    subsection_id: Mapped[int] = mapped_column(ForeignKey("subsections.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    subsection: Mapped["Subsection"] = relationship(back_populates="entries")

    characters: Mapped[list["Character"]] = relationship(
        secondary=entry_character_links,
        back_populates="entries",
    )
    places: Mapped[list["Place"]] = relationship(
        secondary=entry_place_links,
        back_populates="entries",
    )
    events: Mapped[list["Event"]] = relationship(
        secondary=entry_event_links,
        back_populates="entries",
    )
    factions: Mapped[list["Faction"]] = relationship(
        secondary=entry_faction_links,
        back_populates="entries",
    )
    items: Mapped[list["Item"]] = relationship(
        secondary=entry_item_links,
        back_populates="entries",
    )
    image_assets: Mapped[list["ImageAsset"]] = relationship(
        secondary=entry_image_links,
        back_populates="entries",
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary=entry_tag_links,
        back_populates="entries",
    )

