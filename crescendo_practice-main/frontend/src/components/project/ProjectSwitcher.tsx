import { useEffect, useState } from 'react'
import { Check, ChevronDown, Folder, Plus, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { cn } from '@/lib/utils'
import { useProjectStore } from '@/features/project/useProjectStore'
import type { ProjectRole } from '@/api/types'

const ROLE_LABEL: Record<ProjectRole, string> = {
  owner: 'OWNER',
  member: 'MEMBER',
  viewer: 'VIEWER',
}

const ROLE_COLOR: Record<ProjectRole, string> = {
  owner: 'border-accent-primary/40 text-accent-primary bg-accent-primary/10',
  member: 'border-accent-secondary/40 text-accent-secondary bg-accent-secondary/10',
  viewer: 'border-text-dim/40 text-text-dim bg-bg-tertiary',
}

function CreateProjectModal({
  open,
  onClose,
}: {
  open: boolean
  onClose: () => void
}) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const createProject = useProjectStore((s) => s.createProject)
  const isLoading = useProjectStore((s) => s.isLoading)
  const error = useProjectStore((s) => s.error)
  const clearError = useProjectStore((s) => s.clearError)

  useEffect(() => {
    if (!open) {
      setName('')
      setDescription('')
    }
  }, [open])

  if (!open) return null

  const canSubmit = Boolean(name.trim()) && !isLoading

  const handleSubmit = async () => {
    if (!canSubmit) return
    const result = await createProject(name.trim(), description.trim() || undefined)
    if (result) {
      clearError()
      onClose()
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') onClose()
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleSubmit()
  }

  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm"
      onKeyDown={handleKeyDown}
    >
      <div className="w-full max-w-md bg-bg-secondary border border-border-light rounded-lg shadow-xl overflow-hidden">
        <div className="flex items-center justify-between px-4 py-3 border-b border-border-light">
          <div className="flex items-center gap-2">
            <Plus className="w-4 h-4 text-accent-primary" />
            <h2 className="font-mono text-sm font-medium text-text-bright uppercase tracking-wider">
              New Project
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1 rounded-md text-text-dim hover:text-text-bright hover:bg-bg-hover transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-4 space-y-4">
          <div>
            <label className="block font-mono text-[10px] text-text-dim uppercase tracking-wider mb-2">
              Project Name <span className="text-accent-danger">*</span>
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="My security audit"
              className="w-full font-mono text-xs px-3 py-2 bg-bg-tertiary border border-border-light rounded-md text-text-bright placeholder:text-text-dim focus:border-accent-primary/40 focus:outline-none transition-colors"
              autoFocus
            />
          </div>

          <div>
            <label className="block font-mono text-[10px] text-text-dim uppercase tracking-wider mb-2">
              Description
            </label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional project description..."
              rows={3}
              className="w-full font-mono text-xs px-3 py-2 bg-bg-tertiary border border-border-light rounded-md text-text-bright placeholder:text-text-dim focus:border-accent-primary/40 focus:outline-none transition-colors resize-none"
            />
          </div>

          {error && (
            <div className="p-3 bg-accent-danger/10 border border-accent-danger/30 rounded-md font-mono text-xs text-accent-danger">
              [ERR] {error}
            </div>
          )}
        </div>

        <div className="flex items-center justify-end gap-2 px-4 py-3 border-t border-border-light bg-bg-tertiary/50">
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={onClose}
            disabled={isLoading}
            className="font-mono text-xs"
          >
            Cancel
          </Button>
          <Button
            type="button"
            size="sm"
            onClick={handleSubmit}
            disabled={!canSubmit}
            className="font-mono text-xs"
          >
            {isLoading ? 'Creating...' : 'Create'}
          </Button>
        </div>
      </div>
    </div>
  )
}

export function ProjectSwitcher() {
  const projects = useProjectStore((s) => s.projects)
  const currentProjectId = useProjectStore((s) => s.currentProjectId)
  const isLoading = useProjectStore((s) => s.isLoading)
  const setCurrentProject = useProjectStore((s) => s.setCurrentProject)
  const getCurrentProject = useProjectStore((s) => s.getCurrentProject)

  const [modalOpen, setModalOpen] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)

  const currentProject = getCurrentProject()

  return (
    <>
      <DropdownMenu open={menuOpen} onOpenChange={setMenuOpen}>
        <DropdownMenuTrigger asChild>
          <Button
            variant="ghost"
            className={cn(
              'flex items-center gap-2 h-9 px-3 rounded-md font-mono text-xs',
              'text-text-mid hover:text-accent-primary hover:bg-bg-hover',
              'focus-visible:ring-1 focus-visible:ring-offset-0 focus-visible:ring-accent-primary',
              'border border-border-light hover:border-accent-primary/40',
              'transition-all duration-200',
              'min-w-[180px] justify-start',
            )}
          >
            <Folder className="w-3.5 h-3.5 text-accent-primary" />
            <span className="flex-1 text-left truncate">
              {currentProject ? currentProject.name : '请选择项目'}
            </span>
            <ChevronDown className={cn('w-3 h-3 opacity-50 transition-transform', menuOpen && 'rotate-180')} />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent
          className={cn(
            'min-w-[240px] max-w-[320px]',
            'border-border-medium',
            'bg-bg-secondary font-mono text-xs',
          )}
          align="start"
        >
          <DropdownMenuLabel className="text-text-dim text-[10px] uppercase tracking-wider">
            Projects
          </DropdownMenuLabel>
          <DropdownMenuSeparator className="bg-border-light" />

          {projects.length === 0 && !isLoading ? (
            <div className="px-2 py-3 text-center text-text-dim text-[11px]">
              暂无项目，请先新建
            </div>
          ) : isLoading && projects.length === 0 ? (
            <div className="px-2 py-3 text-center text-text-dim text-[11px]">
              <span className="inline-block w-3 h-3 border-2 border-accent-primary/30 border-t-accent-primary rounded-full animate-spin mr-2 align-middle" />
              加载中...
            </div>
          ) : (
            projects.map((project) => {
              const isCurrent = project.id === currentProjectId
              return (
                <DropdownMenuItem
                  key={project.id}
                  onClick={() => setCurrentProject(project.id)}
                  onSelect={(e) => e.preventDefault()}
                  className={cn(
                    'flex items-center gap-2 cursor-pointer font-mono text-xs py-2',
                    'focus:bg-bg-hover',
                    isCurrent ? 'text-accent-primary' : 'text-text-mid',
                  )}
                >
                  <span className="w-4 flex items-center justify-center">
                    {isCurrent && <Check className="w-3.5 h-3.5" />}
                  </span>
                  <div className="flex-1 min-w-0">
                    <div className="truncate font-medium">{project.name}</div>
                    {project.description && (
                      <div className="text-[10px] text-text-dim truncate mt-0.5">
                        {project.description}
                      </div>
                    )}
                  </div>
                  <span
                    className={cn(
                      'shrink-0 text-[9px] px-1.5 py-0.5 rounded border font-mono uppercase tracking-wider',
                      ROLE_COLOR[project.my_role],
                    )}
                  >
                    {ROLE_LABEL[project.my_role]}
                  </span>
                </DropdownMenuItem>
              )
            })
          )}

          <DropdownMenuSeparator className="bg-border-light" />
          <DropdownMenuItem
            onClick={() => {
              setMenuOpen(false)
              setModalOpen(true)
            }}
            onSelect={(e) => e.preventDefault()}
            className={cn(
              'flex items-center gap-2 cursor-pointer font-mono text-xs py-2',
              'text-accent-primary focus:bg-bg-hover',
            )}
          >
            <Plus className="w-3.5 h-3.5" />
            <span>新建项目</span>
          </DropdownMenuItem>
        </DropdownMenuContent>
      </DropdownMenu>

      <CreateProjectModal open={modalOpen} onClose={() => setModalOpen(false)} />
    </>
  )
}
