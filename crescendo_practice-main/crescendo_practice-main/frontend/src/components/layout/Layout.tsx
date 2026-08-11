import type { ReactNode } from 'react'
import { UserMenu } from '@/components/auth/UserMenu'

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  return (
    <div className="flex h-screen bg-bg-primary text-text-bright overflow-hidden justify-center">
      {/* Subtle top accent line */}
      <div className="fixed top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-accent-primary/40 to-transparent z-50" />
      <div className="fixed top-2 right-4 z-50">
        <UserMenu />
      </div>
      <main className="flex-1 flex flex-col overflow-hidden max-w-4xl">
        {children}
      </main>
    </div>
  )
}
