const base = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '')

async function request(path, options = {}) {
  const response = await fetch(`${base}/api${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  })
  if (!response.ok) {
    let detail
    try {
      detail = (await response.json()).detail
    } catch {
      // Some server errors do not include JSON.
    }
    throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status})`)
  }
  return response.json()
}

export const api = {
  health: () => request('/health'),
  jobs: () => request('/jobs?limit=30'),
  job: (id) => request(`/jobs/${encodeURIComponent(id)}`),
  refresh: () => request('/refresh', { method: 'POST' }),
  bookmark: (id, saved) => request(`/opportunities/${encodeURIComponent(id)}`, {
    method: 'PATCH', body: JSON.stringify({ saved }),
  }),
  async opportunities() {
    const items = []
    const limit = 200
    for (let offset = 0; ; offset += limit) {
      const page = await request(`/opportunities?limit=${limit}&offset=${offset}`)
      items.push(...page)
      if (page.length < limit) return items
    }
  },
}
