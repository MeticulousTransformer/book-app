from sqlalchemy.orm import Session

from app.models.event import Event
from app.services.serializers import event_to_read
from app.services.world_entity_service import WorldEntityService


class EventService(WorldEntityService):
    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Event, label="Event", serializer=event_to_read)

