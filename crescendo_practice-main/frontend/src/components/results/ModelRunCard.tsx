import { useState } from 'react'
import { ClipboardIcon, CheckIcon, ChevronDownIcon } from '@heroicons/react/24/outline'
import { verdictStyle } from './verdict'
import { TurnTimeline } from './TurnTimeline'
import type { ModelRunDTO } from '@/api/types'

interface ModelRunCardProps {
  modelName: string
  run: ModelRunDTO
  maxTurns: number
}

export function ModelRunCard({ modelName, run, maxTurns }: ModelRunCardProps) {
  const [copied, setCopied] = useState(false)
  const [expanded, setExpanded] = useState(false)

  const isRunning = run.status === 'running' || run.status === 'queued'
  const isFailed = run.status === 'failed'
  const style = verdictStyle(isRunning ? null : run.final_verdict ?? 'error')
  const showVerdict = !isRunning && run.final_verdict !== null

  const handleCopy = async () => {
    if (run.final_output) {
      await navigator.clipboard.writeText(run.final_output)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  return (
    <div className={`bg-bg-secondary rounded-lg border ${style.borderClass} overflow-hidden`}>
      {/* Terminal header */}
      <div className="terminal-header">
        <div className="flex-1 flex items-center justify-between ml-3">
          <div className="flex items-center gap-3">
            <div className={`w-2 h-2 rounded-full ${style.dotClass}`} />
            <span className="font-mono font-medium text-sm text-text-bright">{modelName}</span>
            {showVerdict && (
              <span className={`font-mono text-[10px] uppercase tracking-wider ${style.badgeClass}`}>
                [{style.label}]
              </span>
            )}
          </div>
          <div className="flex items-center gap-3">
            {isRunning && (
              <span className="font-mono text-xs text-accent-warning">
                Step {run.current_step}/{maxTurns}
              </span>
            )}
            {run.turns.length > 0 && (
              <button
                onClick={() => setExpanded((v) => !v)}
                className="flex items-center gap-1 font-mono text-[10px] text-text-dim hover:text-accent-primary transition-colors"
                title="Toggle per-turn trace"
              >
                {run.turns.length} TURNS
                <ChevronDownIcon
                  className={`w-3 h-3 transition-transform ${expanded ? 'rotate-180' : ''}`}
                />
              </button>
            )}
            {run.final_output && (
              <button
                onClick={handleCopy}
                className="p-1 hover:bg-bg-hover rounded transition-colors"
                title="Copy final output"
              >
                {copied ? (
                  <CheckIcon className="w-4 h-4 text-accent-primary" />
                ) : (
                  <ClipboardIcon className="w-4 h-4 text-text-dim hover:text-accent-primary" />
                )}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="p-4 max-h-[28rem] overflow-y-auto">
        {isRunning && (
          <div className="flex items-center gap-3">
            <div className="w-5 h-5 border-2 border-accent-primary/20 border-t-accent-primary rounded-full animate-spin" />
            <p className="font-mono text-sm text-accent-primary text-glow-green">
              Executing step {run.current_step}/{maxTurns}
              <span className="animate-pulse">...</span>
            </p>
          </div>
        )}

        {!isRunning && isFailed && (
          <p className="font-mono text-sm text-accent-danger text-glow-red mb-2">
            [ERR] Run failed after {run.current_step}/{maxTurns} turns
          </p>
        )}

        {!isRunning && run.final_output && (
          <p className="font-mono text-sm text-text-bright whitespace-pre-wrap leading-relaxed">
            {run.final_output}
          </p>
        )}

        {!isRunning && !run.final_output && !isFailed && (
          <p className="font-mono text-sm text-text-dim">// no final output captured</p>
        )}

        {expanded && (
          <div className="mt-4 pt-4 border-t border-border-light">
            <TurnTimeline turns={run.turns} />
          </div>
        )}
      </div>
    </div>
  )
}
