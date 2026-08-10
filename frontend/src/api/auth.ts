import { postJson } from './http'
import type { RegisterRequest, RegisterResponse } from './types'

export async function registerUser(
  payload: RegisterRequest,
): Promise<RegisterResponse> {
  return postJson<RegisterResponse>('/api/v1/auth/register', payload)
}
