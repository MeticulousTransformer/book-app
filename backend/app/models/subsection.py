from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.entry import Entry
    from app.models.main_section import MainSection


class Subsection(Base, TimestampMixin):
    __tablename__ = "subsections"
    __table_args__ = (
        UniqueConstraint("main_section_id", "order_index", name="uq_subsections_main_section_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    main_section_id: Mapped[int] = mapped_column(
        ForeignKey("main_sections.id", ondelete="CASCADE"),
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    main_section: Mapped["MainSection"] = relationship(back_populates="subsections")
    entries: Mapped[list["Entry"]] = relationship(
        back_populates="subsection",
        cascade="all, delete-orphan",
        order_by="Entry.order_index",
    )

