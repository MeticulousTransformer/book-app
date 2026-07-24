import { apiRequest } from "./apiClient";

export const sectionsApi = {
  listMainSections: (bookId, params, options = {}) =>
    apiRequest(`/books/${bookId}/main-sections`, { query: params, ...options }),
  createMainSection: (bookId, payload, options = {}) =>
    apiRequest(`/books/${bookId}/main-sections`, {
      method: "POST",
      body: payload,
      ...options,
    }),
  deleteMainSection: (mainSectionId, { force = false, ...options } = {}) =>
    apiRequest(`/main-sections/${mainSectionId}`, {
      method: "DELETE",
      query: { force },
      ...options,
    }),
  listSubsections: (mainSectionId, params, options = {}) =>
    apiRequest(`/main-sections/${mainSectionId}/subsections`, { query: params, ...options }),
  createSubsection: (mainSectionId, payload, options = {}) =>
    apiRequest(`/main-sections/${mainSectionId}/subsections`, {
      method: "POST",
      body: payload,
      ...options,
    }),
  deleteSubsection: (subsectionId, { force = false, ...options } = {}) =>
    apiRequest(`/subsections/${subsectionId}`, {
      method: "DELETE",
      query: { force },
      ...options,
    }),
  reorderMainSections: (bookId, orderedIds, options = {}) =>
    apiRequest(`/books/${bookId}/main-sections/reorder`, {
      method: "PATCH",
      body: { ordered_ids: orderedIds },
      ...options,
    }),
  reorderSubsections: (mainSectionId, orderedIds, options = {}) =>
    apiRequest(`/main-sections/${mainSectionId}/subsections/reorder`, {
      method: "PATCH",
      body: { ordered_ids: orderedIds },
      ...options,
    }),
};
