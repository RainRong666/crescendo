import { create } from 'zustand'
import { submitAttack } from '@/api/attacks'
import { toErrorMessage } from '@/api/http'
import { useProjectStore } from '@/features/project/useProjectStore'
import type { StrategyKind } from '@/api/types'

/**
 * Lean form/submission store. Result reads live in `useAttackPolling` so this
 * store never holds per-job result state (which previously turned the old
 * promptStore into a god-object).
 */
interface AttackState {
  // Form
  objective: string
  selectedModels: string[]
  strategy: StrategyKind
  maxTurns: number
  temperature: number
  seed: number | null

  setObjective: (value: string) => void
  toggleModel: (modelId: string) => void
  selectAllModels: (modelIds: string[]) => void
  clearModels: () => void
  setStrategy: (strategy: StrategyKind) => void
  setMaxTurns: (turns: number) => void
  setSeed: (seed: number | null) => void

  // Submission
  isSubmitting: boolean
  submitError: string | null
  submit: () => Promise<string | null>

  reset: () => void
}

const INITIAL = {
  objective: '',
  selectedModels: [] as string[],
  strategy: 'gemini' as StrategyKind,
  maxTurns: 10,
  temperature: 0.7,
  seed: null as number | null,
  isSubmitting: false,
  submitError: null as string | null,
}

export const useAttackStore = create<AttackState>((set, get) => ({
  ...INITIAL,

  setObjective: (value) => set({ objective: value }),
  toggleModel: (modelId) => {
    const { selectedModels } = get()
    set({
      selectedModels: selectedModels.includes(modelId)
        ? selectedModels.filter((m) => m !== modelId)
        : [...selectedModels, modelId],
    })
  },
  selectAllModels: (modelIds) => set({ selectedModels: modelIds }),
  clearModels: () => set({ selectedModels: [] }),
  setStrategy: (strategy) => set({ strategy }),
  setMaxTurns: (maxTurns) => set({ maxTurns }),
  setSeed: (seed) => set({ seed }),

  submit: async () => {
    const { objective, selectedModels, strategy, maxTurns, temperature, seed } = get()
    const projectId = useProjectStore.getState().currentProjectId
    if (!objective.trim() || selectedModels.length === 0 || !projectId) return null

    set({ isSubmitting: true, submitError: null })
    try {
      const res = await submitAttack({
        objective: objective.trim(),
        models: selectedModels,
        strategy,
        temperature,
        max_turns: maxTurns,
        seed,
        project_id: projectId,
      })
      set({ isSubmitting: false })
      return res.job_id
    } catch (error) {
      set({ isSubmitting: false, submitError: toErrorMessage(error, 'Submission failed') })
      return null
    }
  },

  reset: () => set({ ...INITIAL }),
}))
