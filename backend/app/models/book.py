from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.models.links import book_image_links

if TYPE_CHECKING:
    from app.models.image_asset import ImageAsset
    from app.models.main_section import MainSection
    from app.models.world import World


class Book(Base, TimestampMixin):
    __tablename__ = "books"
    __table_args__ = (
        UniqueConstraint("world_id", "order_index", name="uq_books_world_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    world_id: Mapped[int] = mapped_column(ForeignKey("worlds.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    world: Mapped["World"] = relationship(back_populates="books")
    main_sections: Mapped[list["MainSection"]] = relationship(
        back_populates="book",
        cascade="all, delete-orphan",
        order_by="MainSection.order_index",
    )
    image_assets: Mapped[list["ImageAsset"]] = relationship(
        secondary=book_image_links,
        back_populates="books",
    )
