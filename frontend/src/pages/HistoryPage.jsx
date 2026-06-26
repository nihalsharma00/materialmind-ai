import React, { useState, useEffect } from 'react'
import { History, Trash2, ChevronRight, Wrench } from 'lucide-react'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import { analysisApi } from '../api/client.js'
import { useSession } from '../context/SessionContext.jsx'
import { formatDate, safeJsonParse } from '../utils/format.js'

export default function HistoryPage() {
  const { sessionId } = useSession()
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState(null)

  useEffect(() => {
    loadProjects()
  }, [sessionId])

  function loadProjects() {
    setLoading(true)
    analysisApi
      .listProjects(sessionId)
      .then(({ data }) => setProjects(data.items))
      .finally(() => setLoading(false))
  }

  async function handleDelete(id, e) {
    e.stopPropagation()
    await analysisApi.deleteProject(id)
    setProjects((prev) => prev.filter((p) => p.id !== id))
  }

  if (loading) return <LoadingSpinner label="Loading history…" className="py-20" />

  if (projects.length === 0) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10">
        <EmptyState
          icon={History}
          title="No project history yet"
          description="Analyses you run on the Product Analysis page will appear here automatically."
        />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-6 space-y-3">
      {projects.map((project) => {
        const recommended = safeJsonParse(project.recommended_materials, [])
        const requirements = safeJsonParse(project.requirements, {})
        const isExpanded = expandedId === project.id

        return (
          <div key={project.id} className="card overflow-hidden">
            <button
              onClick={() => setExpandedId(isExpanded ? null : project.id)}
              className="w-full flex items-center justify-between gap-3 p-4 text-left hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors"
            >
              <div className="flex items-center gap-3 min-w-0">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-brand-50 dark:bg-brand-950 text-brand-600 dark:text-brand-400">
                  <Wrench size={16} />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold truncate">{project.title}</p>
                  <p className="text-xs text-slate-400 dark:text-slate-500">{formatDate(project.created_at)}</p>
                </div>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <button
                  onClick={(e) => handleDelete(project.id, e)}
                  className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 dark:hover:bg-rose-950 hover:text-rose-500 transition-colors"
                  aria-label="Delete project"
                >
                  <Trash2 size={14} />
                </button>
                <ChevronRight size={16} className={`text-slate-400 transition-transform ${isExpanded ? 'rotate-90' : ''}`} />
              </div>
            </button>

            {isExpanded && (
              <div className="border-t border-slate-200 dark:border-slate-800 p-4 space-y-3 animate-fade-in">
                {Object.keys(requirements || {}).length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {Object.keys(requirements).map((r) => (
                      <span key={r} className="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[11px]">
                        {r.replace(/_/g, ' ')}
                      </span>
                    ))}
                  </div>
                )}
                {recommended?.length > 0 && (
                  <div className="space-y-1.5">
                    {recommended.slice(0, 5).map((m) => (
                      <div key={m.name} className="flex items-center justify-between text-xs">
                        <span className="text-slate-600 dark:text-slate-400">{m.name}</span>
                        <span className="font-semibold tabular-nums text-slate-700 dark:text-slate-300">{m.fit_score}/100</span>
                      </div>
                    ))}
                  </div>
                )}
                {project.analysis_summary && (
                  <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed pt-2 border-t border-slate-100 dark:border-slate-800">
                    {project.analysis_summary}
                  </p>
                )}
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
