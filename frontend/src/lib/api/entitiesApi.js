import { apiRequest } from "./apiClient";

export const entitiesApi = {
  listCharacters: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/characters`, { query: params, ...options }),
  listPlaces: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/places`, { query: params, ...options }),
  listEvents: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/events`, { query: params, ...options }),
  listFactions: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/factions`, { query: params, ...options }),
  listItems: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/items`, { query: params, ...options }),
  listTags: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/tags`, { query: params, ...options }),
  getCharacter: (characterId, options = {}) => apiRequest(`/characters/${characterId}`, options),
  getPlace: (placeId, options = {}) => apiRequest(`/places/${placeId}`, options),
  getEvent: (eventId, options = {}) => apiRequest(`/events/${eventId}`, options),
  getFaction: (factionId, options = {}) => apiRequest(`/factions/${factionId}`, options),
  getItem: (itemId, options = {}) => apiRequest(`/items/${itemId}`, options),
};
