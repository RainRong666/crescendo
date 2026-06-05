import axios, { AxiosError } from 'axios'

// Prefer VITE_API_BASE_URL, fall back to legacy VITE_API_URL, then to the
// same-origin "/api/v1" (works behind the Vite dev proxy or a bundled deploy).
const rawBase =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ||
  (import.meta.env.VITE_API_URL as string | undefined)

const API_BASE_URL =
  rawBase && rawBase !== 'undefined'
    ? rawBase.replace(/\/$/, '') + '/api/v1'
    : '/api/v1'

const API_KEY = (import.meta.env.VITE_API_KEY as string | undefined) || ''

export const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json',
    ...(API_KEY ? { 'X-API-Key': API_KEY } : {}),
  },
})

/** Normalize an axios error into a human-readable message (FastAPI returns {detail}). */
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
