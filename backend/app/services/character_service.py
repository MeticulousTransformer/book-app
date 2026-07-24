from sqlalchemy.orm import Session

from app.models.character import Character
from app.services.serializers import character_to_read
from app.services.world_entity_service import WorldEntityService


class CharacterService(WorldEntityService):
    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Character, label="Character", serializer=character_to_read)

