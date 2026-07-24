from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.links import entry_faction_links, faction_image_links, faction_tag_links

if TYPE_CHECKING:
    from app.models.entry import Entry
    from app.models.image_asset import ImageAsset
    from app.models.tag import Tag
    from app.models.world import World


class Faction(Base, TimestampMixin):
    __tablename__ = "factions"

    id: Mapped[int] = mapped_column(primary_key=True)
    world_id: Mapped[int] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    world: Mapped["World"] = relationship(back_populates="factions")
    entries: Mapped[list["Entry"]] = relationship(
        secondary=entry_faction_links,
        back_populates="factions",
    )
    image_assets: Mapped[list["ImageAsset"]] = relationship(
        secondary=faction_image_links,
        back_populates="factions",
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary=faction_tag_links,
        back_populates="factions",
    )

