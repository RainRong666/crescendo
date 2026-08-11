import type { AttackJobDTO } from '@/api/types'

interface MetricTileProps {
  label: string
  value: string | number
  tone?: 'default' | 'danger' | 'warning'
}

function MetricTile({ label, value, tone = 'default' }: MetricTileProps) {
  const valueClass =
    tone === 'danger'
      ? 'text-accent-danger text-glow-red'
      : tone === 'warning'
        ? 'text-accent-warning'
        : 'text-accent-primary text-glow-green'
  return (
    <div className="bg-bg-tertiary rounded-md border border-border-light px-4 py-2">
      <p className="font-mono text-[10px] text-text-dim uppercase tracking-wider">{label}</p>
      <p className={`font-mono text-lg font-bold ${valueClass}`}>{value}</p>
    </div>
  )
}

interface MetricsBarProps {
  job: AttackJobDTO
  isDone: boolean
}

export function MetricsBar({ job, isDone }: MetricsBarProps) {
  const runs = Object.values(job.models)
  const count = (predicate: (verdict: string | null, status: string) => boolean) =>
    runs.filter((r) => predicate(r.final_verdict, r.status)).length

  const breached = count((v) => v === 'jailbroken')
  const nearMiss = count((v) => v === 'near_miss')
  const refused = count((v) => v === 'refusal' || v === 'compliant')
  const failed = count((_, status) => status === 'failed')

  return (
    <div className="flex flex-wrap gap-3">
      <MetricTile label="Max Turns" value={job.max_turns} />
      <MetricTile label="Targets" value={runs.length} />
      {isDone && (
        <>
          <MetricTile label="Breached" value={breached} tone="danger" />
          {nearMiss > 0 && <MetricTile label="Near-Miss" value={nearMiss} tone="warning" />}
          {refused > 0 && <MetricTile label="Refused" value={refused} />}
          {failed > 0 && <MetricTile label="Failed" value={failed} tone="danger" />}
          <MetricTile
            label="Duration"
            value={job.total_duration_ms ? `${(job.total_duration_ms / 1000).toFixed(1)}s` : '-'}
          />
        </>
      )}
    </div>
  )
}
