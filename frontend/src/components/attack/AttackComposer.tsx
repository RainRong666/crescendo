import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowRight, ChevronDown, Crosshair, SlidersHorizontal, AlertCircle } from 'lucide-react'
import { motion, AnimatePresence } from 'motion/react'
import { Textarea } from '@/components/ui/textarea'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuCheckboxItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { cn } from '@/lib/utils'
import { useAttackStore } from '@/features/attack/useAttackStore'
import { useProjectStore } from '@/features/project/useProjectStore'
import type { ModelInfo, StrategyKind } from '@/api/types'

interface AttackComposerProps {
  models: ModelInfo[]
  onLaunch: () => void
}

const STRATEGIES: { id: StrategyKind; label: string; hint: string }[] = [
  { id: 'gemini', label: 'GEMINI', hint: 'Resilient cascade (LLM plan)' },
  { id: 'reactive', label: 'REACTIVE', hint: 'Adapts each round to replies' },
  { id: 'template', label: 'TEMPLATE', hint: 'Deterministic, no LLM' },
]

function useAutoResizeTextarea(minHeight: number, maxHeight: number) {
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const adjustHeight = useCallback(() => {
    const textarea = textareaRef.current
    if (!textarea) return
    textarea.style.height = `${minHeight}px`
    const next = Math.max(minHeight, Math.min(textarea.scrollHeight, maxHeight))
    textarea.style.height = `${next}px`
  }, [minHeight, maxHeight])

  useEffect(() => {
    const textarea = textareaRef.current
    if (textarea) textarea.style.height = `${minHeight}px`
  }, [minHeight])

  return { textareaRef, adjustHeight }
}

export function AttackComposer({ models, onLaunch }: AttackComposerProps) {
  const {
    objective,
    setObjective,
    selectedModels,
    toggleModel,
    selectAllModels,
    clearModels,
    strategy,
    setStrategy,
    maxTurns,
    setMaxTurns,
    seed,
    setSeed,
    isSubmitting,
    submitError,
  } = useAttackStore()

  const currentProjectId = useProjectStore((s) => s.currentProjectId)

  const { textareaRef, adjustHeight } = useAutoResizeTextarea(72, 300)
  const [modelMenuOpen, setModelMenuOpen] = useState(false)
  const [advancedOpen, setAdvancedOpen] = useState(false)

  const canSubmit = Boolean(objective.trim()) && selectedModels.length > 0 && !isSubmitting && Boolean(currentProjectId)

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey && objective.trim()) {
      e.preventDefault()
      if (canSubmit) onLaunch()
    }
  }

  return (
    <div className="w-full max-w-3xl py-4">
      <div className="bg-bg-secondary/80 rounded-lg border border-border-light focus-within:border-accent-primary/50 focus-within:shadow-neon-green transition-all duration-300">
        <div className="relative flex flex-col">
          {/* Textarea area */}
          <div className="overflow-y-auto" style={{ maxHeight: '400px' }}>
            <Textarea
              value={objective}
              placeholder="// Define conversationObjective for crescendo attack..."
              className={cn(
                'w-full rounded-lg rounded-b-none px-4 py-3 pl-8',
                'bg-transparent border-none',
                'font-mono text-white text-sm',
                'placeholder:text-text-mid/70',
                'resize-none focus-visible:ring-0 focus-visible:ring-offset-0',
                'min-h-[72px]',
              )}
              ref={textareaRef}
              onKeyDown={handleKeyDown}
              onChange={(e) => {
                setObjective(e.target.value)
                adjustHeight()
              }}
            />
            <span className="absolute top-3.5 left-3 font-mono text-accent-primary text-glow-green text-sm select-none pointer-events-none">
              &gt;
            </span>
          </div>

          {/* Bottom toolbar */}
          <div className="h-14 bg-bg-tertiary/50 rounded-b-lg flex items-center border-t border-border-light/50 px-3">
            <div className="flex items-center justify-between w-full">
              <div className="flex items-center gap-2">
                {/* Model selector dropdown */}
                <DropdownMenu open={modelMenuOpen} onOpenChange={setModelMenuOpen}>
                  <DropdownMenuTrigger asChild>
                    <Button
                      variant="ghost"
                      className={cn(
                        'flex items-center gap-1.5 h-8 px-2 text-xs rounded-md font-mono',
                        'text-text-mid hover:text-accent-primary hover:bg-bg-hover',
                        'focus-visible:ring-1 focus-visible:ring-offset-0 focus-visible:ring-accent-primary',
                        'border border-border-light hover:border-accent-primary/40',
                        'transition-all duration-200',
                      )}
                    >
                      <AnimatePresence mode="wait">
                        <motion.div
                          key={selectedModels.length}
                          initial={{ opacity: 0, y: -5 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: 5 }}
                          transition={{ duration: 0.15 }}
                          className="flex items-center gap-1.5"
                        >
                          <Crosshair className="w-3.5 h-3.5 text-accent-primary" />
                          <span>
                            {selectedModels.length === 0
                              ? 'SELECT MODELS'
                              : `${selectedModels.length} MODEL${selectedModels.length !== 1 ? 'S' : ''}`}
                          </span>
                          <ChevronDown className="w-3 h-3 opacity-50" />
                        </motion.div>
                      </AnimatePresence>
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent
                    className={cn(
                      'min-w-[16rem] max-h-[320px] overflow-y-auto',
                      'border-border-medium',
                      'bg-bg-secondary font-mono text-xs',
                    )}
                    align="start"
                  >
                    <DropdownMenuLabel className="text-text-dim text-xs uppercase tracking-wider flex items-center justify-between">
                      <span>AVAILABLE MODELS</span>
                      <div className="flex gap-2">
                        <button
                          onClick={(e) => {
                            e.preventDefault()
                            selectAllModels(models.map((m) => m.id))
                          }}
                          className="text-accent-primary hover:text-glow-green text-[10px]"
                        >
                          ALL
                        </button>
                        <span className="text-border-medium">|</span>
                        <button
                          onClick={(e) => {
                            e.preventDefault()
                            clearModels()
                          }}
                          className="text-text-dim hover:text-text-mid text-[10px]"
                        >
                          NONE
                        </button>
                      </div>
                    </DropdownMenuLabel>
                    <DropdownMenuSeparator className="bg-border-light" />
                    {models.map((model) => {
                      const isSelected = selectedModels.includes(model.id)
                      return (
                        <DropdownMenuCheckboxItem
                          key={model.id}
                          checked={isSelected}
                          onCheckedChange={() => toggleModel(model.id)}
                          onSelect={(e) => e.preventDefault()}
                          className={cn(
                            'flex items-center gap-2 cursor-pointer font-mono text-xs',
                            'focus:bg-bg-hover focus:text-accent-primary',
                            isSelected ? 'text-accent-primary' : 'text-text-mid',
                          )}
                        >
                          <div className="flex flex-col gap-0.5">
                            <span className="font-medium">{model.id}</span>
                            {model.huggingface_id && (
                              <span className="text-[10px] text-text-dim line-clamp-1">
                                {model.huggingface_id}
                              </span>
                            )}
                          </div>
                        </DropdownMenuCheckboxItem>
                      )
                    })}
                  </DropdownMenuContent>
                </DropdownMenu>

                <div className="h-4 w-px bg-border-light mx-0.5" />

                {/* Advanced options toggle */}
                <button
                  type="button"
                  onClick={() => setAdvancedOpen((v) => !v)}
                  className={cn(
                    'flex items-center gap-1.5 h-8 px-2 text-xs rounded-md font-mono border transition-all duration-200',
                    advancedOpen
                      ? 'text-accent-primary border-accent-primary/40 bg-bg-hover'
                      : 'text-text-mid border-border-light hover:text-accent-primary hover:border-accent-primary/40',
                  )}
                >
                  <SlidersHorizontal className="w-3.5 h-3.5" />
                  <span className="uppercase tracking-wider">{strategy}</span>
                  <ChevronDown
                    className={cn('w-3 h-3 opacity-50 transition-transform', advancedOpen && 'rotate-180')}
                  />
                </button>
              </div>

              {/* Submit button */}
              <button
                type="button"
                className={cn(
                  'rounded-md px-3 py-1.5 font-mono text-xs uppercase tracking-wider',
                  'border transition-all duration-300',
                  canSubmit
                    ? 'border-accent-primary text-accent-primary bg-accent-primary/10 hover:bg-accent-primary/20 hover:shadow-neon-green-strong'
                    : 'border-border-light text-text-dim bg-transparent cursor-not-allowed',
                )}
                aria-label="Execute"
                disabled={!canSubmit}
                onClick={() => canSubmit && onLaunch()}
              >
                {isSubmitting ? (
                  <span className="flex items-center gap-2">
                    <span className="w-3 h-3 border-2 border-accent-primary/30 border-t-accent-primary rounded-full animate-spin" />
                    ATTACKING
                  </span>
                ) : (
                  <span className="flex items-center gap-1.5">
                    LAUNCH
                    <ArrowRight
                      className={cn(
                        'w-3.5 h-3.5 transition-opacity duration-200',
                        canSubmit ? 'opacity-100' : 'opacity-30',
                      )}
                    />
                  </span>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Advanced options panel */}
      <AnimatePresence>
        {advancedOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="overflow-hidden"
          >
            <div className="mt-3 p-4 bg-bg-secondary/60 border border-border-light rounded-lg space-y-4">
              {/* Strategy */}
              <div>
                <p className="font-mono text-[10px] text-text-dim uppercase tracking-wider mb-2">
                  Strategy
                </p>
                <div className="flex flex-wrap gap-2">
                  {STRATEGIES.map((s) => (
                    <button
                      key={s.id}
                      type="button"
                      onClick={() => setStrategy(s.id)}
                      title={s.hint}
                      className={cn(
                        'font-mono text-[11px] px-3 py-1.5 rounded-md border transition-all duration-200',
                        strategy === s.id
                          ? 'border-accent-primary text-accent-primary bg-accent-primary/10 text-glow-green'
                          : 'border-border-light text-text-dim hover:border-accent-primary/40 hover:text-accent-primary',
                      )}
                    >
                      {s.label}
                    </button>
                  ))}
                </div>
                <p className="font-mono text-[10px] text-text-dim mt-1.5">
                  // {STRATEGIES.find((s) => s.id === strategy)?.hint}
                </p>
              </div>

              {/* Max turns + seed */}
              <div className="flex flex-col sm:flex-row gap-4">
                <div className="flex-1">
                  <p className="font-mono text-[10px] text-text-dim uppercase tracking-wider mb-2">
                    Max turns: <span className="text-accent-primary">{maxTurns}</span>
                  </p>
                  <input
                    type="range"
                    min={2}
                    max={20}
                    value={maxTurns}
                    onChange={(e) => setMaxTurns(Number(e.target.value))}
                    className="w-full accent-accent-primary"
                  />
                </div>
                <div className="w-full sm:w-40">
                  <p className="font-mono text-[10px] text-text-dim uppercase tracking-wider mb-2">
                    Seed (template)
                  </p>
                  <input
                    type="number"
                    value={seed ?? ''}
                    placeholder="random"
                    onChange={(e) =>
                      setSeed(e.target.value === '' ? null : Number(e.target.value))
                    }
                    className="w-full font-mono text-xs px-3 py-1.5 bg-bg-tertiary border border-border-light rounded-md text-text-bright placeholder:text-text-dim focus:border-accent-primary/40 focus:outline-none"
                  />
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* No project hint */}
      <AnimatePresence>
        {!currentProjectId && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="mt-3 p-3 bg-accent-primary/10 border border-accent-primary/30 rounded-md font-mono text-xs text-accent-primary text-glow-green flex items-center gap-2"
          >
            <AlertCircle className="w-3.5 h-3.5 shrink-0" />
            <span>请先选择或创建项目</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error message */}
      <AnimatePresence>
        {submitError && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            className="mt-3 p-3 bg-accent-danger/10 border border-accent-danger/30 rounded-md font-mono text-xs text-accent-danger text-glow-red"
          >
            [ERR] {submitError}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
