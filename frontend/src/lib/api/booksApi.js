import { apiRequest } from "./apiClient";

export const booksApi = {
  listByWorld: (worldId, params, options = {}) =>
    apiRequest(`/worlds/${worldId}/books`, { query: params, ...options }),
  get: (bookId, options = {}) => apiRequest(`/books/${bookId}`, options),
  create: (worldId, payload, options = {}) =>
    apiRequest(`/worlds/${worldId}/books`, {
      method: "POST",
      body: payload,
      ...options,
    }),
  delete: (bookId, { force = false, ...options } = {}) =>
    apiRequest(`/books/${bookId}`, {
      method: "DELETE",
      query: { force },
      ...options,
    }),
};
