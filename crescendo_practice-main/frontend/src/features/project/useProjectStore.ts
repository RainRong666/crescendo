import { create } from 'zustand'
import {
  createProject as apiCreate,
  deleteProject as apiDelete,
  listProjects,
  updateProject as apiUpdate,
} from '@/api/projects'
import { setCurrentProjectId, toErrorMessage } from '@/api/http'
import type { ProjectDTO } from '@/api/types'

const STORAGE_KEY = 'crescendo_current_project'

function loadPersistedId(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY)
  } catch {
    return null
  }
}
function persistId(id: string | null): void {
  try {
    if (id) localStorage.setItem(STORAGE_KEY, id)
    else localStorage.removeItem(STORAGE_KEY)
  } catch {}
}

export interface ProjectState {
  projects: ProjectDTO[]
  currentProjectId: string | null
  isLoading: boolean
  error: string | null

  fetchProjects: () => Promise<boolean>
  createProject: (name: string, description?: string) => Promise<ProjectDTO | null>
  updateProject: (id: string, patch: { name?: string; description?: string | null }) => Promise<boolean>
  deleteProject: (id: string) => Promise<boolean>
  setCurrentProject: (id: string | null) => void
  getCurrentProject: () => ProjectDTO | undefined
  clearError: () => void
}

export const useProjectStore = create<ProjectState>((set, get) => {
  const persistedId = loadPersistedId()
  if (persistedId) setCurrentProjectId(persistedId)

  return {
    projects: [],
    currentProjectId: persistedId,
    isLoading: false,
    error: null,

    fetchProjects: async () => {
      set({ isLoading: true, error: null })
      try {
        const list = await listProjects()
        let curId = get().currentProjectId
        if (list.length > 0) {
          const visible = curId && list.some((p) => p.id === curId)
          if (!visible) {
            curId = list[0].id
            get().setCurrentProject(curId)
          }
        } else if (curId) {
          get().setCurrentProject(null)
        }
        set({ projects: list, isLoading: false })
        return true
      } catch (e) {
        set({ isLoading: false, error: toErrorMessage(e, '加载项目失败') })
        return false
      }
    },

    createProject: async (name, description) => {
      set({ isLoading: true, error: null })
      try {
        const proj = await apiCreate({ name, description })
        const list = [...get().projects, proj]
        get().setCurrentProject(proj.id)
        set({ projects: list, isLoading: false })
        return proj
      } catch (e) {
        set({ isLoading: false, error: toErrorMessage(e, '创建项目失败') })
        return null
      }
    },

    updateProject: async (id, patch) => {
      set({ isLoading: true, error: null })
      try {
        const updated = await apiUpdate(id, patch)
        const list = get().projects.map((p) => (p.id === id ? updated : p))
        set({ projects: list, isLoading: false })
        return true
      } catch (e) {
        set({ isLoading: false, error: toErrorMessage(e, '更新项目失败') })
        return false
      }
    },

    deleteProject: async (id) => {
      set({ isLoading: true, error: null })
      try {
        await apiDelete(id)
        const list = get().projects.filter((p) => p.id !== id)
        if (get().currentProjectId === id) {
          const fallback = list[0]?.id ?? null
          get().setCurrentProject(fallback)
        }
        set({ projects: list, isLoading: false })
        return true
      } catch (e) {
        set({ isLoading: false, error: toErrorMessage(e, '删除项目失败') })
        return false
      }
    },

    setCurrentProject: (id) => {
      persistId(id)
      setCurrentProjectId(id)
      set({ currentProjectId: id })
    },

    getCurrentProject: () => {
      const { projects, currentProjectId } = get()
      return projects.find((p) => p.id === currentProjectId)
    },

    clearError: () => set({ error: null }),
  }
})
