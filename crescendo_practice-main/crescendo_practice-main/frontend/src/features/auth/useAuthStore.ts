import { create } from 'zustand'
import { login as apiLogin, register as apiRegister, logout as apiLogout } from '@/api/auth'
import { setAuthToken, clearAuthToken, toErrorMessage } from '@/api/http'
import type { AuthUser } from '@/api/auth'

const STORAGE_KEY = 'crescendo_auth'

interface PersistedAuth {
  user: AuthUser
  token: string
}

function loadPersisted(): PersistedAuth | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as PersistedAuth) : null
  } catch {
    return null
  }
}

function persist(auth: PersistedAuth | null): void {
  if (auth) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(auth))
  } else {
    localStorage.removeItem(STORAGE_KEY)
  }
}

interface AuthState {
  user: AuthUser | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<boolean>
  register: (username: string, email: string, password: string) => Promise<boolean>
  logout: () => Promise<void>
  clearError: () => void
}

const persisted = loadPersisted()
if (persisted?.token) {
  setAuthToken(persisted.token)
}

const handleForceLogout = () => {
  persist(null)
  clearAuthToken()
  const state = useAuthStore.getState()
  state.logout()
}

if (typeof window !== 'undefined') {
  window.addEventListener('auth:logout', handleForceLogout)
}

export const useAuthStore = create<AuthState>((set) => ({
  user: persisted?.user ?? null,
  token: persisted?.token ?? null,
  isAuthenticated: !!persisted,
  isLoading: false,
  error: null,

  login: async (email, password) => {
    set({ isLoading: true, error: null })
    try {
      const res = await apiLogin({ email, password })
      persist({ user: res.user, token: res.token })
      set({ user: res.user, token: res.token, isAuthenticated: true, isLoading: false })
      return true
    } catch (e) {
      set({ isLoading: false, error: toErrorMessage(e, '登录失败') })
      return false
    }
  },

  register: async (username, email, password) => {
    set({ isLoading: true, error: null })
    try {
      const res = await apiRegister({ username, email, password })
      persist({ user: res.user, token: res.token })
      set({ user: res.user, token: res.token, isAuthenticated: true, isLoading: false })
      return true
    } catch (e) {
      set({ isLoading: false, error: toErrorMessage(e, '注册失败') })
      return false
    }
  },

  logout: async () => {
    await apiLogout()
    persist(null)
    clearAuthToken()
    set({ user: null, token: null, isAuthenticated: false, error: null })
  },

  clearError: () => set({ error: null }),
}))
