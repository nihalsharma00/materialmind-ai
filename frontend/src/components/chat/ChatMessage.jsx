import React from 'react'
import { Bot, User, Tag } from 'lucide-react'
import { Link } from 'react-router-dom'
import clsx from 'clsx'

export default function ChatMessage({ role, content, referencedMaterials = [] }) {
  const isUser = role === 'user'

  return (
    <div className={clsx('flex gap-3 animate-slide-up', isUser ? 'justify-end' : 'justify-start')}>
      {!isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-brand-700 text-white">
          <Bot size={16} />
        </div>
      )}
      <div className={clsx('max-w-[80%] space-y-2', isUser && 'flex flex-col items-end')}>
        <div
          className={clsx(
            'rounded-2xl px-4 py-2.5 text-sm whitespace-pre-wrap leading-relaxed',
            isUser
              ? 'bg-brand-600 text-white rounded-tr-sm'
              : 'bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 rounded-tl-sm'
          )}
        >
          {content}
        </div>
        {referencedMaterials?.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {referencedMaterials.map((name) => (
              <Link
                key={name}
                to={`/search?q=${encodeURIComponent(name)}`}
                className="inline-flex items-center gap-1 rounded-full bg-brand-50 dark:bg-brand-950 px-2.5 py-1 text-[11px] font-medium text-brand-700 dark:text-brand-300 hover:bg-brand-100 dark:hover:bg-brand-900 transition-colors"
              >
                <Tag size={10} />
                {name}
              </Link>
            ))}
          </div>
        )}
      </div>
      {isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 dark:bg-slate-700 text-slate-600 dark:text-slate-300">
          <User size={16} />
        </div>
      )}
    </div>
  )
}
