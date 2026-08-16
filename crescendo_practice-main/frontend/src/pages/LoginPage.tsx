import { useState, type FormEvent, type ReactNode } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/features/auth/useAuthStore'
import { Button } from '@/components/ui/button'

type Mode = 'login' | 'register'

const INPUT_CLASS =
  'flex h-10 w-full rounded-md border border-input bg-bg-tertiary px-3 py-2 font-mono text-sm text-text-bright placeholder:text-text-dim/50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-bg-primary transition-colors'

export function LoginPage() {
  const navigate = useNavigate()
  const { login, register, isLoading, error, clearError } = useAuthStore()
  const [mode, setMode] = useState<Mode>('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  const switchMode = (next: Mode) => {
    setMode(next)
    clearError()
  }

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    const ok =
      mode === 'login'
        ? await login(email, password)
        : await register(username, email, password)
    if (ok) navigate('/', { replace: true })
  }

  return (
    <div className="flex-1 flex flex-col items-center justify-center px-6 py-10 overflow-y-auto">
      <div className="w-full max-w-md">
        <div className="terminal-header justify-between">
          <span className="font-mono text-[11px] text-text-dim tracking-[0.2em] uppercase ml-3">
            auth//{mode}
          </span>
          <span className="font-mono text-[10px] text-accent-primary/70 tracking-[0.2em] uppercase">
            secure_channel
          </span>
        </div>

        <div className="border border-t-0 border-border-light bg-bg-secondary/60 p-6 shadow-neon-green">
          <h1 className="font-mono text-xl font-semibold text-text-bright mb-1">
            <span className="text-accent-primary text-glow-green">$</span>{' '}
            {mode === 'login' ? 'access terminal' : 'create identity'}
            <span className="cursor-blink" />
          </h1>
          <p className="font-mono text-xs text-text-mid mb-6">
            //{' '}
            {mode === 'login'
              ? 'authenticate to enter the engine'
              : 'provision a new operator account'}
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'register' && (
              <Field label="username">
                <input
                  type="text"
                  required
                  autoFocus
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="neo"
                  className={INPUT_CLASS}
                />
              </Field>
            )}
            <Field label="email">
              <input
                type="email"
                required
                autoFocus={mode === 'login'}
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="operator@inxx.ai"
                className={INPUT_CLASS}
              />
            </Field>
            <Field label="password">
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className={INPUT_CLASS}
              />
            </Field>

            {error && (
              <div className="font-mono text-xs text-accent-danger border border-accent-danger/40 bg-accent-danger/10 px-3 py-2 rounded-md">
                [err] {error}
              </div>
            )}

            <Button
              type="submit"
              disabled={isLoading}
              className="w-full font-mono uppercase tracking-[0.15em]"
            >
              {isLoading ? '> processing...' : mode === 'login' ? '> login' : '> register'}
            </Button>
          </form>

          <div className="mt-6 text-center font-mono text-xs text-text-mid">
            {mode === 'login' ? 'no identity?' : 'already provisioned?'}{' '}
            <button
              type="button"
              onClick={() => switchMode(mode === 'login' ? 'register' : 'login')}
              className="text-accent-primary hover:text-glow-green underline-offset-2 hover:underline"
            >
              {mode === 'login' ? 'register →' : '← login'}
            </button>
          </div>
        </div>


      </div>
    </div>
  )
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="font-mono text-[10px] text-text-mid tracking-[0.2em] uppercase mb-1.5 block">
        {label}
      </span>
      {children}
    </label>
  )
}
