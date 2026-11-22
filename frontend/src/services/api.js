async function request(path, options = {}) {
  const token = localStorage.getItem("ff_token");
  const res = await fetch(`/api${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
  });
  if (!res.ok) {
    if (res.status === 401 && token) {
      localStorage.removeItem("ff_token");
    }
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch { /* keep default */ }
    throw new Error(detail);
  }
  const type = res.headers.get("content-type") || "";
  return type.includes("json") ? res.json() : res.text();
}

export const api = {
  createIdea: (payload) => request("/ideas", { method: "POST", body: JSON.stringify(payload) }),
  validate: (ideaId) => request(`/validation/${ideaId}`, { method: "POST" }),
  report: (id) => request(`/reports/${id}`),
  reports: () => request("/reports"),
  markdown: (id) => request(`/reports/${id}/markdown`),
  scenario: (body) => request("/forecasts/scenario", { method: "POST", body: JSON.stringify(body) }),
  login: (email, password) => request("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (email, password) => request("/auth/register", { method: "POST", body: JSON.stringify({ email, password }) }),
  me: () => request("/auth/me"),
  logout: () => request("/auth/logout", { method: "POST" }),
  submitFeedback: (payload) => request("/feedback", { method: "POST", body: JSON.stringify(payload) }),
  myFeedback: () => request("/feedback/my"),
};
