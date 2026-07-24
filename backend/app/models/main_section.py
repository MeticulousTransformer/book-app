from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.book import Book
    from app.models.subsection import Subsection


class MainSection(Base, TimestampMixin):
    __tablename__ = "main_sections"
    __table_args__ = (
        UniqueConstraint("book_id", "order_index", name="uq_main_sections_book_order"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    book: Mapped["Book"] = relationship(back_populates="main_sections")
    subsections: Mapped[list["Subsection"]] = relationship(
        back_populates="main_section",
        cascade="all, delete-orphan",
        order_by="Subsection.order_index",
    )

