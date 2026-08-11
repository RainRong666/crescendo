import { http } from './http'
import type {
  AttackJobDTO,
  ModelsResponse,
  SubmitAttackRequest,
  SubmitAttackResponse,
} from './types'

/** POST /attacks - submit a new multi-turn attack job. */
export async function submitAttack(
  payload: SubmitAttackRequest,
): Promise<SubmitAttackResponse> {
  const { data } = await http.post<SubmitAttackResponse>('/attacks', payload)
  return data
}

/** GET /attacks/{id} - current job state (Redis-backed projection). */
export async function getAttack(jobId: string): Promise<AttackJobDTO> {
  const { data } = await http.get<AttackJobDTO>(`/attacks/${jobId}`)
  return data
}

/** GET /attacks/{id}/trace - durable audit snapshot straight from Postgres. */
export async function getAttackTrace(jobId: string): Promise<AttackJobDTO> {
  const { data } = await http.get<AttackJobDTO>(`/attacks/${jobId}/trace`)
  return data
}

/** GET /models - available target models. */
export async function getModels(): Promise<ModelsResponse> {
  const { data } = await http.get<ModelsResponse>('/models')
  return data
}
