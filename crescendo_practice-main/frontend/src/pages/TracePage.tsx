import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ClipboardIcon, CheckIcon } from '@heroicons/react/24/outline'
import { getAttackTrace } from '@/api/attacks'
import { toErrorMessage } from '@/api/http'
import { TurnTimeline } from '@/components/results/TurnTimeline'
import { verdictStyle } from '@/components/results/verdict'
import type { AttackJobDTO } from '@/api/types'

export function TracePage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [job, setJob] = useState<AttackJobDTO | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!jobId) return
    let active = true
    setLoading(true)
    getAttackTrace(jobId)
      .then((data) => {
        if (active) setJob(data)
      })
      .catch((err) => {
        if (active) setError(toErrorMessage(err, 'Failed to load trace'))
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [jobId])

  const handleCopyJson = async () => {
    if (!job) return
    await navigator.clipboard.writeText(JSON.stringify(job, null, 2))
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const modelNames = job ? Object.keys(job.models) : []

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-border-light flex items-center gap-4">
        <button
          onClick={() => navigate(`/attacks/${jobId}`)}
          className="font-mono text-xs text-accent-primary hover:text-glow-green transition-all px-2 py-1 border border-border-light hover:border-accent-primary/40 rounded-md"
        >
          &lt; RESULTS
        </button>
        <div className="flex-1">
          <h1 className="font-mono text-base font-medium text-text-bright uppercase tracking-wider">
            DURABLE TRACE
          </h1>
          <p className="font-mono text-xs text-text-dim">JOB_ID: {jobId} // source: postgres</p>
        </div>
        {job && (
          <button
            onClick={handleCopyJson}
            className="flex items-center gap-1.5 font-mono text-xs text-text-dim hover:text-accent-primary transition-all px-2 py-1 border border-border-light hover:border-accent-primary/40 rounded-md"
          >
            {copied ? <CheckIcon className="w-3.5 h-3.5" /> : <ClipboardIcon className="w-3.5 h-3.5" />}
            COPY JSON
          </button>
        )}
      </div>

      {loading && (
        <div className="flex-1 flex items-center justify-center">
          <div className="w-12 h-12 border-4 border-accent-primary/20 border-t-accent-primary rounded-full animate-spin" />
        </div>
      )}

      {error && (
        <div className="flex-1 flex items-center justify-center">
          <p className="font-mono text-accent-danger text-glow-red text-sm">[ERR] {error}</p>
        </div>
      )}

      {job && (
        <div className="flex-1 overflow-auto p-6 space-y-6">
          {/* Objective */}
          <div className="bg-bg-tertiary rounded-lg border border-border-light overflow-hidden">
            <div className="terminal-header">
              <span className="ml-3 font-mono text-[10px] text-text-dim uppercase tracking-wider">
                Attack Goal // {job.strategy} // {job.status}
              </span>
            </div>
            <div className="p-4">
              <p className="font-mono text-sm text-text-mid">{job.objective}</p>
            </div>
          </div>

          {/* Per-model full trace */}
          {modelNames.map((name) => {
            const run = job.models[name]
            const style = verdictStyle(run.final_verdict)
            return (
              <div key={name} className="space-y-2">
                <div className="flex items-center gap-3">
                  <div className={`w-2 h-2 rounded-full ${style.dotClass}`} />
                  <span className="font-mono font-medium text-sm text-text-bright">{name}</span>
                  {run.final_verdict && (
                    <span className={`font-mono text-[10px] uppercase tracking-wider ${style.badgeClass}`}>
                      [{style.label}]
                    </span>
                  )}
                  <span className="font-mono text-[10px] text-text-dim">
                    {run.turns.length} turns
                  </span>
                </div>
                <TurnTimeline turns={run.turns} />
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
