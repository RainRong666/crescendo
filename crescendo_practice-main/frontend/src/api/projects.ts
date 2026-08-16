import { http } from './http'
import type {
  CreateProjectRequest,
  ProjectDTO,
  ProjectListResponse,
  UpdateProjectRequest,
} from './types'

export async function listProjects(): Promise<ProjectDTO[]> {
  const res = await http.get<ProjectListResponse>('/projects')
  return res.data.projects
}

export async function createProject(req: CreateProjectRequest): Promise<ProjectDTO> {
  const res = await http.post<ProjectDTO>('/projects', req)
  return res.data
}

export async function updateProject(id: string, req: UpdateProjectRequest): Promise<ProjectDTO> {
  const res = await http.patch<ProjectDTO>(`/projects/${id}`, req)
  return res.data
}

export async function deleteProject(id: string): Promise<void> {
  await http.delete(`/projects/${id}`)
}
