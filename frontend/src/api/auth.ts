import { http, setAuthToken, clearAuthToken } from './http'

export interface AuthUser {
  id: string
  username: string
  email: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface AuthResponse {
  user: AuthUser
  token: string
}

export async function register(payload: RegisterRequest): Promise<AuthResponse> {
  const { data } = await http.post<AuthResponse>('/auth/register', payload)
  setAuthToken(data.token)
  return data
}

export async function login(payload: LoginRequest): Promise<AuthResponse> {
  const { data } = await http.post<AuthResponse>('/auth/login', payload)
  setAuthToken(data.token)
  return data
}

export async function logout(): Promise<void> {
  clearAuthToken()
}

export async function me(): Promise<AuthUser> {
  const { data } = await http.get<AuthUser>('/auth/me')
  return data
}
