import { apiRequest } from "./apiClient";

export const galleryApi = {
  listByWorld: (worldId, params) => apiRequest(`/worlds/${worldId}/image-assets`, { query: params }),
  upload: (worldId, formData) =>
    apiRequest(`/worlds/${worldId}/image-assets/upload`, { method: "POST", body: formData }),
  remove: (imageAssetId, force = false) =>
    apiRequest(`/image-assets/${imageAssetId}`, { method: "DELETE", query: { force } }),
};
