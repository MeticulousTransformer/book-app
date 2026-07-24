import { apiRequest } from "./apiClient";

export const worldsApi = {
  list: (params, options = {}) => apiRequest("/worlds", { query: params, ...options }),
  get: (worldId, options = {}) => apiRequest(`/worlds/${worldId}`, options),
  create: (payload, options = {}) =>
    apiRequest("/worlds", { method: "POST", body: payload, ...options }),
  delete: (worldId, { force = false, ...options } = {}) =>
    apiRequest(`/worlds/${worldId}`, {
      method: "DELETE",
      query: { force },
      ...options,
    }),
};
