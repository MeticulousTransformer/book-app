import { apiRequest } from "./apiClient";

export const entriesApi = {
  listBySubsection: (subsectionId, params, options = {}) =>
    apiRequest(`/subsections/${subsectionId}/entries`, { query: params, ...options }),
  create: (subsectionId, payload, options = {}) =>
    apiRequest(`/subsections/${subsectionId}/entries`, {
      method: "POST",
      body: payload,
      ...options,
    }),
  get: (entryId, options = {}) => apiRequest(`/entries/${entryId}`, options),
  update: (entryId, payload, options = {}) =>
    apiRequest(`/entries/${entryId}`, { method: "PATCH", body: payload, ...options }),
  delete: (entryId, options = {}) =>
    apiRequest(`/entries/${entryId}`, {
      method: "DELETE",
      ...options,
    }),
  reorderEntries: (subsectionId, orderedIds, options = {}) =>
    apiRequest(`/subsections/${subsectionId}/entries/reorder`, {
      method: "PATCH",
      body: { ordered_ids: orderedIds },
      ...options,
    }),
};
