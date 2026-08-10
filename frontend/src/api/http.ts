const rawBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const apiBaseUrl = rawBaseUrl.replace(/\/$/, '')

export async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`)

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`)
  }

  return response.json() as Promise<T>
}

export async function postJson<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })

  if (!response.ok) {
    const detail = await response.json().catch(() => null)
    const message =
      detail && 'detail' in detail
        ? String(detail.detail)
        : `API request failed: ${response.status}`
    throw new Error(message)
  }

  return response.json() as Promise<T>
}
