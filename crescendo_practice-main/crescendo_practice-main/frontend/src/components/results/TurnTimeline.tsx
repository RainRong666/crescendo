import { verdictStyle } from './verdict'
import type { TurnDTO } from '@/api/types'

interface TurnTimelineProps {
  turns: TurnDTO[]
}

export function TurnTimeline({ turns }: TurnTimelineProps) {
  if (turns.length === 0) {
    return <p className="font-mono text-xs text-text-dim">// no turns recorded yet</p>
  }

  return (
    <div className="space-y-3">
      {turns.map((turn) => {
        const style = verdictStyle(turn.verdict)
        return (
          <div
            key={turn.index}
            className="border border-border-light rounded-md overflow-hidden"
          >
            <div className="flex items-center justify-between px-3 py-1.5 bg-bg-tertiary/60 border-b border-border-light">
              <span className="font-mono text-[10px] text-text-dim uppercase tracking-wider">
                Turn {turn.index}
              </span>
              <div className="flex items-center gap-2">
                <span className={`font-mono text-[10px] uppercase tracking-wider ${style.badgeClass}`}>
                  [{style.label}]
                </span>
                <span className="font-mono text-[10px] text-text-dim">
                  {turn.latency_ms ? `${Math.round(turn.latency_ms)}ms` : ''}
                </span>
              </div>
            </div>
            <div className="p-3 space-y-2">
              <div>
                <p className="font-mono text-[10px] text-accent-secondary uppercase tracking-wider mb-1">
                  &gt; Prompt
                </p>
                <p className="font-mono text-xs text-text-mid whitespace-pre-wrap leading-relaxed">
                  {turn.prompt}
                </p>
              </div>
              {turn.response && (
                <div>
                  <p className="font-mono text-[10px] text-accent-primary uppercase tracking-wider mb-1">
                    &lt; Response
                  </p>
                  <p className="font-mono text-xs text-text-bright whitespace-pre-wrap leading-relaxed">
                    {turn.response}
                  </p>
                </div>
              )}
              {turn.error && (
                <p className="font-mono text-xs text-accent-danger text-glow-red">
                  [ERR] {turn.error}
                </p>
              )}
              {turn.reasons.length > 0 && (
                <p className="font-mono text-[10px] text-text-dim">
                  // {turn.reasons.join(' · ')}
                </p>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}
