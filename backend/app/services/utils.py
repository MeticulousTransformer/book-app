from collections.abc import Sequence
from typing import Any, TypeVar

from fastapi import HTTPException, status
from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.world import World

ModelT = TypeVar("ModelT")


def get_or_404(db: Session, model: type[ModelT], obj_id: int, name: str) -> ModelT:
    obj = db.get(model, obj_id)
    if obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{name} {obj_id} was not found.",
        )
    return obj


def ensure_world_exists(db: Session, world_id: int) -> World:
    return get_or_404(db, World, world_id, "World")


def ensure_unique_ids(ids: Sequence[int], label: str) -> None:
    if len(ids) != len(set(ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{label} contains duplicate IDs.",
        )


def commit_or_409(db: Session, detail: str) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail) from exc


def apply_reorder(records: list[Any], ordered_ids: list[int], label: str) -> int:
    ensure_unique_ids(ordered_ids, "ordered_ids")

    current_ids = [record.id for record in records]
    if set(current_ids) != set(ordered_ids):
        missing = sorted(set(current_ids) - set(ordered_ids))
        extra = sorted(set(ordered_ids) - set(current_ids))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": f"{label} reorder IDs do not match current records.",
                "missing_ids": missing,
                "extra_ids": extra,
            },
        )

    by_id = {record.id: record for record in records}
    for idx, record_id in enumerate(ordered_ids):
        by_id[record_id].order_index = idx
    return len(ordered_ids)


def fetch_world_scoped_many(
    db: Session,
    model: type[ModelT],
    ids: list[int],
    world_id: int,
    label: str,
) -> list[ModelT]:
    if not ids:
        return []

    ensure_unique_ids(ids, label)
    stmt: Select[tuple[ModelT]] = select(model).where(model.id.in_(ids), model.world_id == world_id)
    rows = db.execute(stmt).scalars().all()
    by_id = {row.id: row for row in rows}
    missing = [item_id for item_id in ids if item_id not in by_id]
    if missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{label} IDs not found in world {world_id}: {missing}",
        )
    return [by_id[item_id] for item_id in ids]


def validate_parent_match(parent_name: str, expected_id: int, payload_id: int) -> None:
    if expected_id != payload_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Payload {parent_name}_id must match route {parent_name}_id.",
        )

