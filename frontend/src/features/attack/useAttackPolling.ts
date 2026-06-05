import { useEffect, useRef, useState } from 'react'
import { getAttack } from '@/api/attacks'
import { toErrorMessage } from '@/api/http'
import type { AttackJobDTO } from '@/api/types'

interface PollingState {
  job: AttackJobDTO | null
  isPolling: boolean
  error: string | null
}

const BASE_INTERVAL_MS = 2000
const MAX_INTERVAL_MS = 8000
const MAX_ATTEMPTS = 300 // ~10 min worst case
const MAX_CONSECUTIVE_ERRORS = 5

/**
 * Polls GET /attacks/{id} until the job reaches a terminal state. Encapsulates
 * the bounded backoff loop (exponential on errors) and cancels cleanly on
 * unmount or when jobId changes. Returns the latest successful snapshot.
 */
export function useAttackPolling(jobId: string | undefined): PollingState {
  const [job, setJob] = useState<AttackJobDTO | null>(null)
  const [isPolling, setIsPolling] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const cancelledRef = useRef(false)

  useEffect(() => {
    if (!jobId) return

    cancelledRef.current = false
    setJob(null)
    setError(null)
    setIsPolling(true)

    let interval = BASE_INTERVAL_MS
    let consecutiveErrors = 0
    let timer: ReturnType<typeof setTimeout> | undefined

    const sleep = (ms: number) =>
      new Promise<void>((resolve) => {
        timer = setTimeout(resolve, ms)
      })

    const run = async () => {
      for (let attempt = 0; attempt < MAX_ATTEMPTS; attempt++) {
        if (cancelledRef.current) return
        try {
          const snapshot = await getAttack(jobId)
          if (cancelledRef.current) return
          consecutiveErrors = 0
          interval = BASE_INTERVAL_MS
          setJob(snapshot)
          setError(null)
          if (snapshot.status === 'completed' || snapshot.status === 'failed') {
            return
          }
        } catch (err) {
          consecutiveErrors += 1
          interval = Math.min(interval * 2, MAX_INTERVAL_MS)
          if (consecutiveErrors >= MAX_CONSECUTIVE_ERRORS) {
            if (!cancelledRef.current) setError(toErrorMessage(err, 'Polling failed'))
            return
          }
        }
        await sleep(interval)
      }
    }

    run().finally(() => {
      if (!cancelledRef.current) setIsPolling(false)
    })

    return () => {
      cancelledRef.current = true
      if (timer) clearTimeout(timer)
    }
  }, [jobId])

  return { job, isPolling, error }
}
