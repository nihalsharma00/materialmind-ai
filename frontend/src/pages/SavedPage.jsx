import React, { useState, useEffect } from 'react'
import { Bookmark, Trash2, GitCompare, Wrench, FileText } from 'lucide-react'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import { savedApi } from '../api/client.js'
import { useSession } from '../context/SessionContext.jsx'
import { formatDate, safeJsonParse } from '../utils/format.js'

const TYPE_ICONS = {
  comparison: GitCompare,
  recommendation: Wrench,
  report: FileText,
}

export default function SavedPage() {
  const { sessionId } = useSession()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState(null)

  useEffect(() => {
    loadSaved()
  }, [sessionId])

  function loadSaved() {
    setLoading(true)
    savedApi
      .list(sessionId)
      .then(({ data }) => setItems(data.items))
      .finally(() => setLoading(false))
  }

  async function handleDelete(id, e) {
    e.stopPropagation()
    await savedApi.remove(id)
    setItems((prev) => prev.filter((i) => i.id !== id))
  }

  if (loading) return <LoadingSpinner label="Loading saved analyses…" className="py-20" />

  if (items.length === 0) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10">
        <EmptyState
          icon={Bookmark}
          title="No saved analyses yet"
          description="Bookmark comparisons or product recommendations from the Compare or Product Analysis pages to revisit them here."
        />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-6 space-y-3">
      {items.map((item) => {
        const Icon = TYPE_ICONS[item.analysis_type] || Bookmark
        const materialNames = safeJsonParse(item.material_names, [])
        const isExpanded = expandedId === item.id
        const payload = safeJsonParse(item.payload, {})

        return (
          <div key={item.id} className="card overflow-hidden">
            <button
              onClick={() => setExpandedId(isExpanded ? null : item.id)}
              className="w-full flex items-center justify-between gap-3 p-4 text-left hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors"
            >
              <div className="flex items-center gap-3 min-w-0">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-50 dark:bg-amber-950 text-amber-600 dark:text-amber-400">
                  <Icon size={16} />
                </div>
                <div className="min-w-0">
                  <p className="text-sm font-semibold truncate">{item.title}</p>
                  <p className="text-xs text-slate-400 dark:text-slate-500">
                    {item.analysis_type} · {formatDate(item.created_at)}
                  </p>
                </div>
              </div>
              <button
                onClick={(e) => handleDelete(item.id, e)}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 dark:hover:bg-rose-950 hover:text-rose-500 transition-colors shrink-0"
                aria-label="Delete saved analysis"
              >
                <Trash2 size={14} />
              </button>
            </button>

            {isExpanded && (
              <div className="border-t border-slate-200 dark:border-slate-800 p-4 space-y-3 animate-fade-in">
                {materialNames?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {materialNames.map((name) => (
                      <span key={name} className="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[11px]">
                        {name}
                      </span>
                    ))}
                  </div>
                )}
                {payload.narrative && (
                  <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">{payload.narrative}</p>
                )}
                {payload.tradeoff_summary && (
                  <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">{payload.tradeoff_summary}</p>
                )}
                {item.notes && (
                  <p className="text-xs italic text-slate-400 dark:text-slate-500 pt-2 border-t border-slate-100 dark:border-slate-800">
                    {item.notes}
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
