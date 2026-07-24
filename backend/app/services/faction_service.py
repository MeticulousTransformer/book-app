from sqlalchemy.orm import Session

from app.models.faction import Faction
from app.services.serializers import faction_to_read
from app.services.world_entity_service import WorldEntityService


class FactionService(WorldEntityService):
    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Faction, label="Faction", serializer=faction_to_read)

