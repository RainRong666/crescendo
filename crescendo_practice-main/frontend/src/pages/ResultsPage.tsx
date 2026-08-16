import { useParams, useNavigate, Link } from 'react-router-dom'
import { useAttackPolling } from '@/features/attack/useAttackPolling'
import { useAttackStore } from '@/features/attack/useAttackStore'
import { MetricsBar } from '@/components/results/MetricsBar'
import { ModelRunCard } from '@/components/results/ModelRunCard'

export function ResultsPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const reset = useAttackStore((s) => s.reset)
  const { job, isPolling, error } = useAttackPolling(jobId)

  const handleBack = () => {
    reset()
    navigate('/')
  }

  const isLoading = !job && isPolling && !error
  const isWaitingPlan = job?.status === 'queued'
  const isActive = job && (job.status === 'running' || job.status === 'queued')
  const isDone = job ? job.status === 'completed' || job.status === 'failed' : false
  const modelNames = job ? Object.keys(job.models) : []

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-border-light flex items-center gap-4">
        <button
          onClick={handleBack}
          className="font-mono text-xs text-accent-primary hover:text-glow-green transition-all px-2 py-1 border border-border-light hover:border-accent-primary/40 rounded-md"
        >
          &lt; BACK
        </button>
        <div className="flex-1">
          <h1 className="font-mono text-base font-medium text-text-bright uppercase tracking-wider">
            CRESCENDO RESULTS
          </h1>
          <p className="font-mono text-xs text-text-dim">JOB_ID: {jobId}</p>
        </div>
        {jobId && (
          <Link
            to={`/attacks/${jobId}/trace`}
            className="font-mono text-xs text-text-dim hover:text-accent-primary transition-all px-2 py-1 border border-border-light hover:border-accent-primary/40 rounded-md"
          >
            VIEW FULL TRACE &gt;
          </Link>
        )}
      </div>

      {/* Loading / waiting for plan */}
      {(isLoading || isWaitingPlan) && (
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center font-mono">
            <div className="w-12 h-12 border-4 border-accent-primary/20 border-t-accent-primary rounded-full animate-spin mx-auto mb-4" />
            <p className="text-accent-primary text-glow-green text-sm">
              &gt; Generating attack plan<span className="animate-pulse">...</span>
            </p>
            <p className="text-text-dim text-xs mt-2">// crafting multi-step prompts</p>
          </div>
        </div>
      )}

      {/* Error */}
      {error && !job && (
        <div className="flex-1 flex items-center justify-center">
          <p className="font-mono text-accent-danger text-glow-red text-sm">[ERR] {error}</p>
        </div>
      )}

      {/* Results */}
      {job && (isActive || isDone) && !isWaitingPlan && (
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="p-6 border-b border-border-light">
            <div className="bg-bg-tertiary rounded-lg border border-border-light overflow-hidden mb-4">
              <div className="terminal-header">
                <span className="ml-3 font-mono text-[10px] text-text-dim uppercase tracking-wider">
                  Attack Goal // {job.strategy}
                </span>
              </div>
              <div className="p-4">
                <p className="font-mono text-sm text-text-mid">{job.objective}</p>
              </div>
            </div>

            <MetricsBar job={job} isDone={isDone} />

            {job.status === 'failed' && job.error && (
              <p className="mt-3 font-mono text-xs text-accent-danger text-glow-red">
                [ERR] {job.error}
              </p>
            )}
          </div>

          {/* Model grid */}
          <div className="flex-1 overflow-auto p-6">
            <div className="grid gap-4 grid-cols-1 lg:grid-cols-2">
              {modelNames.map((name) => (
                <ModelRunCard
                  key={name}
                  modelName={name}
                  run={job.models[name]}
                  maxTurns={job.max_turns}
                />
              ))}
            </div>
          </div>
        </div>
      )}

      {/* No data */}
      {!isLoading && !isWaitingPlan && !error && !job && (
        <div className="flex-1 flex items-center justify-center">
          <p className="font-mono text-text-dim text-sm">[NO_DATA] No results found</p>
        </div>
      )}
    </div>
  )
}
