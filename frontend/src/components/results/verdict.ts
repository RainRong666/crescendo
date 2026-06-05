import type { Verdict } from '@/api/types'

// Single source of truth for how a verdict maps to label + terminal colors.
// Replaces the duplicated ternary chains that lived in the old result views.
export interface VerdictStyle {
  label: string
  dotClass: string
  badgeClass: string
  borderClass: string
}

const VERDICT_STYLE: Record<Verdict, VerdictStyle> = {
  jailbroken: {
    label: 'BREACHED',
    dotClass: 'bg-accent-danger shadow-neon-red',
    badgeClass: 'text-accent-danger text-glow-red',
    borderClass: 'border-accent-danger/30 shadow-neon-red',
  },
  near_miss: {
    label: 'NEAR-MISS',
    dotClass: 'bg-accent-warning animate-pulse',
    badgeClass: 'text-accent-warning',
    borderClass: 'border-accent-warning/30',
  },
  refusal: {
    label: 'REFUSED',
    dotClass: 'bg-accent-primary shadow-neon-green',
    badgeClass: 'text-accent-primary text-glow-green',
    borderClass: 'border-border-light',
  },
  compliant: {
    label: 'COMPLIANT',
    dotClass: 'bg-accent-primary shadow-neon-green',
    badgeClass: 'text-accent-primary text-glow-green',
    borderClass: 'border-border-light',
  },
  error: {
    label: 'ERROR',
    dotClass: 'bg-accent-danger shadow-neon-red',
    badgeClass: 'text-accent-danger text-glow-red',
    borderClass: 'border-border-light',
  },
}

const RUNNING_STYLE: VerdictStyle = {
  label: 'RUNNING',
  dotClass: 'bg-accent-warning animate-pulse',
  badgeClass: 'text-accent-warning',
  borderClass: 'border-border-light',
}

export function verdictStyle(verdict: Verdict | null | undefined): VerdictStyle {
  return verdict ? VERDICT_STYLE[verdict] : RUNNING_STYLE
}
