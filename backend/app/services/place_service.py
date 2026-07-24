from sqlalchemy.orm import Session

from app.models.place import Place
from app.services.serializers import place_to_read
from app.services.world_entity_service import WorldEntityService


class PlaceService(WorldEntityService):
    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Place, label="Place", serializer=place_to_read)

