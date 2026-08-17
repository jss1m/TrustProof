const base = import.meta.env.VITE_API_BASE_URL ?? '/api/v1'
const commanderToken = import.meta.env.VITE_COMMANDER_TOKEN ?? 'demo-commander-token'

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${base}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${commanderToken}`, ...(options.headers ?? {}) },
  })
  if (!response.ok) {
    const detail = await response.json().catch(() => ({ detail: response.statusText }))
    throw new Error(detail.detail ?? `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export const post = <T,>(path: string, body?: unknown) => api<T>(path, { method: 'POST', body: body === undefined ? undefined : JSON.stringify(body) })
