import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios'

const rawBase =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ||
  (import.meta.env.VITE_API_URL as string | undefined)

const API_BASE_URL =
  rawBase && rawBase !== 'undefined'
    ? rawBase.replace(/\/$/, '') + '/api/v1'
    : '/api/v1'

/** Module-level auth token store — decouples http from zustand. */
let _authToken: string | null = null

export function setAuthToken(token: string | null): void {
  _authToken = token
}

export function getAuthToken(): string | null {
  return _authToken
}

export function clearAuthToken(): void {
  _authToken = null
}

/** Module-level current project id store — decouples http from zustand. */
let _projectId: string | null = null

export function setCurrentProjectId(id: string | null): void {
  _projectId = id
}

export function getCurrentProjectId(): string | null {
  return _projectId
}

export const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
  },
})

http.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = _authToken
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  const projId = _projectId
  if (projId) {
    config.headers['X-Project-Id'] = projId
  }
  return config
})

const AUTH_ENDPOINTS = ['/auth/login', '/auth/register']

http.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      const url = error.config?.url ?? ''
      const isAuthEndpoint = AUTH_ENDPOINTS.some((ep) => url.includes(ep))
      if (!isAuthEndpoint) {
        clearAuthToken()
        if (typeof window !== 'undefined') {
          window.dispatchEvent(new CustomEvent('auth:logout'))
        }
      }
    }
    return Promise.reject(error)
  },
)

export function toErrorMessage(error: unknown, fallback = 'Request failed'): string {
  if (error instanceof AxiosError) {
    const detail = error.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg
    return error.message
  }
  if (error instanceof Error) return error.message
  return fallback
}
