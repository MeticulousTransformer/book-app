const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

function buildUrl(path, query) {
  const url = new URL(`${API_BASE_URL}${path}`);
  if (!query) return url.toString();

  Object.entries(query).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") return;
    if (Array.isArray(value)) {
      value.forEach((item) => url.searchParams.append(key, item));
      return;
    }
    url.searchParams.set(key, String(value));
  });

  return url.toString();
}

export async function apiRequest(path, { method = "GET", body, query, headers, signal } = {}) {
  const isFormData = body instanceof FormData;
  const response = await fetch(buildUrl(path, query), {
    method,
    body: isFormData ? body : body ? JSON.stringify(body) : undefined,
    headers: isFormData
      ? headers
      : {
          "Content-Type": "application/json",
          ...headers,
        },
    signal,
  });

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = data?.detail || `Request failed (${response.status})`;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}
