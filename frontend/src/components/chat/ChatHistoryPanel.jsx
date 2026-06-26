import React from 'react'
import { Plus, MessageSquare, Trash2, X } from 'lucide-react'
import { formatDate } from '../../utils/format.js'

export default function ChatHistoryPanel({ open, onClose, conversations, activeId, onSelect, onNew, onDelete }) {
  if (!open) return null

  return (
    <>
      <div className="fixed inset-0 z-40 bg-black/40 lg:hidden" onClick={onClose} aria-hidden="true" />
      <div className="fixed lg:absolute inset-y-0 right-0 lg:top-0 lg:right-0 z-50 w-72 bg-white dark:bg-slate-925 border-l border-slate-200 dark:border-slate-800 flex flex-col shadow-xl lg:shadow-lg lg:rounded-bl-xl lg:h-[calc(100%-0px)]">
        <div className="flex items-center justify-between px-4 py-3 border-b border-slate-200 dark:border-slate-800">
          <p className="text-sm font-bold">Chat History</p>
          <button onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800">
            <X size={16} />
          </button>
        </div>

        <button
          onClick={onNew}
          className="flex items-center gap-2 mx-3 mt-3 mb-1 rounded-lg bg-brand-50 dark:bg-brand-950 px-3 py-2.5 text-sm font-semibold text-brand-700 dark:text-brand-300 hover:bg-brand-100 dark:hover:bg-brand-900 transition-colors"
        >
          <Plus size={16} />
          New Chat
        </button>

        <div className="flex-1 overflow-y-auto scrollbar-thin px-2 py-2 space-y-1">
          {conversations.length === 0 && (
            <p className="text-xs text-slate-400 text-center py-8 px-4">No past conversations yet. Start chatting!</p>
          )}
          {conversations.map((conv) => (
            <button
              key={conv.id}
              onClick={() => onSelect(conv.id)}
              className={`group w-full text-left rounded-lg px-3 py-2.5 transition-colors duration-150 ${
                conv.id === activeId
                  ? 'bg-brand-50 dark:bg-brand-950'
                  : 'hover:bg-slate-100 dark:hover:bg-slate-800'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-start gap-2 min-w-0 flex-1">
                  <MessageSquare size={14} className={`mt-0.5 shrink-0 ${conv.id === activeId ? 'text-brand-600 dark:text-brand-400' : 'text-slate-400'}`} />
                  <div className="min-w-0">
                    <p className={`text-xs font-semibold truncate ${conv.id === activeId ? 'text-brand-700 dark:text-brand-300' : 'text-slate-700 dark:text-slate-300'}`}>
                      {conv.title}
                    </p>
                    <p className="text-[11px] text-slate-400 dark:text-slate-500 mt-0.5">{formatDate(conv.updated_at)}</p>
                  </div>
                </div>
                <button
                  onClick={(e) => { e.stopPropagation(); onDelete(conv.id) }}
                  className="shrink-0 rounded p-1 text-slate-300 dark:text-slate-600 opacity-0 group-hover:opacity-100 hover:bg-rose-50 dark:hover:bg-rose-950 hover:text-rose-500 transition-all"
                  aria-label="Delete conversation"
                >
                  <Trash2 size={12} />
                </button>
              </div>
            </button>
          ))}
        </div>
      </div>
    </>
  )
}
