import { entitiesApi } from "../../lib/api/entitiesApi";

export const ENTRY_LINKABLE_ENTITY_TYPES = ["character", "place", "event"];

export const ENTITY_TYPE_CONFIG = {
  character: {
    singularLabel: "Character",
    pluralLabel: "Characters",
    relationField: "character_ids",
    list: (worldId, options = {}) => entitiesApi.listCharacters(worldId, undefined, options),
    get: (entityId, options = {}) => entitiesApi.getCharacter(entityId, options),
  },
  place: {
    singularLabel: "Place",
    pluralLabel: "Places",
    relationField: "place_ids",
    list: (worldId, options = {}) => entitiesApi.listPlaces(worldId, undefined, options),
    get: (entityId, options = {}) => entitiesApi.getPlace(entityId, options),
  },
  event: {
    singularLabel: "Event",
    pluralLabel: "Events",
    relationField: "event_ids",
    list: (worldId, options = {}) => entitiesApi.listEvents(worldId, undefined, options),
    get: (entityId, options = {}) => entitiesApi.getEvent(entityId, options),
  },
  faction: {
    singularLabel: "Faction",
    pluralLabel: "Factions",
    relationField: "faction_ids",
    list: (worldId, options = {}) => entitiesApi.listFactions(worldId, undefined, options),
    get: (entityId, options = {}) => entitiesApi.getFaction(entityId, options),
  },
  item: {
    singularLabel: "Item",
    pluralLabel: "Items",
    relationField: "item_ids",
    list: (worldId, options = {}) => entitiesApi.listItems(worldId, undefined, options),
    get: (entityId, options = {}) => entitiesApi.getItem(entityId, options),
  },
};

export function getEntityTypeConfig(entityType) {
  return ENTITY_TYPE_CONFIG[entityType] || null;
}
