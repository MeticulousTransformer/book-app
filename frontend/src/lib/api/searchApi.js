import { apiRequest } from "./apiClient";

export const searchApi = {
  run: (params, options = {}) => apiRequest("/search", { query: params, ...options }),
};
