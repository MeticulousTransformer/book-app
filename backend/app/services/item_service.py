from sqlalchemy.orm import Session

from app.models.item import Item
from app.services.serializers import item_to_read
from app.services.world_entity_service import WorldEntityService


class ItemService(WorldEntityService):
    def __init__(self, db: Session) -> None:
        super().__init__(db=db, model=Item, label="Item", serializer=item_to_read)

