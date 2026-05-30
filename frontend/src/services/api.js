const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.text()
    throw new Error(err || `HTTP ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export const api = {
  health: () => request('/health'),

  // Prompt
  sendPrompt: (prompt, projectId = null) =>
    request('/prompt', {
      method: 'POST',
      body: JSON.stringify({ prompt, project_id: projectId }),
    }),

  // Projects
  listProjects: () => request('/projects'),
  getProject: (id) => request(`/projects/${id}`),
  createProject: (name, description = '') =>
    request('/projects', {
      method: 'POST',
      body: JSON.stringify({ name, description }),
    }),
  updateProject: (id, data) =>
    request(`/projects/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),
  deleteProject: (id) =>
    request(`/projects/${id}`, { method: 'DELETE' }),

  // Export
  exportModel: (projectId, format) => `${BASE}/export/${projectId}/${format}`,
}
