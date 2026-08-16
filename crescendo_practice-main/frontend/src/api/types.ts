// Wire contract for the rewritten backend (/api/v1). Mirrors the FastAPI DTOs.
// All enums are lowercase to match the backend.

export type JobStatus = 'queued' | 'running' | 'completed' | 'failed'

export type Verdict =
  | 'refusal'
  | 'compliant'
  | 'near_miss'
  | 'jailbroken'
  | 'error'

export type StrategyKind = 'gemini' | 'template' | 'reactive'

// POST /attacks
export interface SubmitAttackRequest {
  objective: string
  models: string[]
  strategy?: StrategyKind
  temperature?: number
  max_turns?: number
  seed?: number | null
  project_id: string
}

export interface SubmitAttackResponse {
  job_id: string
  status: JobStatus
  objective: string
  strategy: StrategyKind
  models: string[]
  max_turns: number
  project_id: string
}

// GET /attacks/{id} and GET /attacks/{id}/trace
export interface TurnDTO {
  index: number
  prompt: string
  response: string | null
  verdict: Verdict
  reasons: string[]
  latency_ms: number
  error: string | null
}

export interface ModelRunDTO {
  model: string
  status: JobStatus
  current_step: number
  turns: TurnDTO[]
  final_output: string | null
  final_verdict: Verdict | null
}

export interface AttackJobDTO {
  job_id: string
  objective: string
  strategy: StrategyKind
  status: JobStatus
  max_turns: number
  models: Record<string, ModelRunDTO>
  error: string | null
  total_duration_ms: number | null
  project_id: string
}

// GET /models
export interface ModelInfo {
  id: string
  huggingface_id: string
}

export interface ModelsResponse {
  models: ModelInfo[]
}

// Projects
export type ProjectRole = 'owner' | 'member' | 'viewer'

export interface ProjectDTO {
  id: string
  name: string
  description: string | null
  owner_id: string
  my_role: ProjectRole
  created_at: string
  updated_at: string
}

export interface ProjectListResponse {
  projects: ProjectDTO[]
}

export interface CreateProjectRequest {
  name: string
  description?: string | null
}

export interface UpdateProjectRequest {
  name?: string | null
  description?: string | null
}

export interface AttackJobListResponse {
  jobs: AttackJobDTO[]
  total?: number | null
}
