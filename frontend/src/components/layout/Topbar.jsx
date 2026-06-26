import React from 'react'
import { Menu } from 'lucide-react'

export default function Topbar({ onMenuClick, title, subtitle }) {
  return (
    <header className="sticky top-0 z-20 flex items-center gap-3 border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-925/80 backdrop-blur-md px-4 py-3 lg:px-6">
      <button
        onClick={onMenuClick}
        className="lg:hidden rounded-lg p-2 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
        aria-label="Open menu"
      >
        <Menu size={20} />
      </button>
      <div>
        <h1 className="text-base font-bold leading-tight">{title}</h1>
        {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400 leading-tight mt-0.5">{subtitle}</p>}
      </div>
    </header>
  )
}
