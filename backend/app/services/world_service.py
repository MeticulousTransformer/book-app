from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.world import World
from app.schemas.common import DeleteResponse
from app.schemas.world import WorldCreate, WorldRead, WorldUpdate
from app.services.serializers import world_to_read
from app.services.utils import commit_or_409, get_or_404


class WorldService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, name_contains: str | None = None) -> list[WorldRead]:
        stmt = select(World).order_by(World.name.asc(), World.id.asc())
        if name_contains:
            term = f"%{name_contains.strip()}%"
            stmt = stmt.where(World.name.ilike(term))

        worlds = self.db.execute(stmt).scalars().all()
        return [world_to_read(world) for world in worlds]

    def create(self, payload: WorldCreate) -> WorldRead:
        world = World(name=payload.name, description=payload.description)
        self.db.add(world)
        commit_or_409(self.db, "World could not be created.")
        self.db.refresh(world)
        return world_to_read(world)

    def get(self, world_id: int) -> WorldRead:
        world = get_or_404(self.db, World, world_id, "World")
        return world_to_read(world)

    def update(self, world_id: int, payload: WorldUpdate) -> WorldRead:
        world = get_or_404(self.db, World, world_id, "World")
        updates = payload.model_dump(exclude_unset=True)
        for key, value in updates.items():
            setattr(world, key, value)

        commit_or_409(self.db, "World could not be updated.")
        self.db.refresh(world)
        return world_to_read(world)

    def delete(self, world_id: int, force: bool = False) -> DeleteResponse:
        world = get_or_404(self.db, World, world_id, "World")

        if not force:
            dependencies = {
                "books": bool(world.books),
                "characters": bool(world.characters),
                "places": bool(world.places),
                "events": bool(world.events),
                "factions": bool(world.factions),
                "items": bool(world.items),
                "image_assets": bool(world.image_assets),
                "tags": bool(world.tags),
            }
            blocking = [name for name, present in dependencies.items() if present]
            if blocking:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "message": f"World {world_id} has dependent records.",
                        "dependencies": blocking,
                        "hint": "Use force=true to delete the world and all dependent records.",
                    },
                )

        self.db.delete(world)
        self.db.commit()
        return DeleteResponse(id=world_id)

