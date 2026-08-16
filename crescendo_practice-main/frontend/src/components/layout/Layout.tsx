import type { ReactNode } from 'react'
import { useEffect } from 'react'
import { UserMenu } from '@/components/auth/UserMenu'
import { ProjectSwitcher } from '@/components/project/ProjectSwitcher'
import { useAuthStore } from '@/features/auth/useAuthStore'
import { useProjectStore } from '@/features/project/useProjectStore'

interface LayoutProps {
  children: ReactNode
}

export function Layout({ children }: LayoutProps) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  const projects = useProjectStore((s) => s.projects)

  useEffect(() => {
    if (isAuthenticated && projects.length === 0) {
      useProjectStore.getState().fetchProjects()
    }
  }, [isAuthenticated, projects.length])

  return (
    <div className="flex h-screen bg-bg-primary text-text-bright overflow-hidden justify-center">
      {/* Subtle top accent line */}
      <div className="fixed top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-accent-primary/40 to-transparent z-50" />
      <div className="fixed top-2 left-4 z-50">
        {isAuthenticated && <ProjectSwitcher />}
      </div>
      <div className="fixed top-2 right-4 z-50">
        <UserMenu />
      </div>
      <main className="flex-1 flex flex-col overflow-hidden max-w-4xl">
        {children}
      </main>
    </div>
  )
}
