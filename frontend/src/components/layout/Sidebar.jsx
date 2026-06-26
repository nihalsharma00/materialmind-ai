import React from 'react'
import { NavLink } from 'react-router-dom'
import {
  MessageSquare,
  GitCompare,
  Database,
  Search,
  Wrench,
  History,
  Bookmark,
  Sun,
  Moon,
  Atom,
} from 'lucide-react'
import { useTheme } from '../../context/ThemeContext.jsx'
import clsx from 'clsx'

const NAV_ITEMS = [
  { to: '/', label: 'AI Chat', icon: MessageSquare },
  { to: '/analyze', label: 'Product Analysis', icon: Wrench },
  { to: '/compare', label: 'Compare Materials', icon: GitCompare },
  { to: '/database', label: 'Material Database', icon: Database },
  { to: '/search', label: 'Search & Filter', icon: Search },
  { to: '/history', label: 'Project History', icon: History },
  { to: '/saved', label: 'Saved Analyses', icon: Bookmark },
]

export default function Sidebar({ open, onClose }) {
  const { theme, toggleTheme } = useTheme()

  return (
    <>
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
      <aside
        className={clsx(
          'fixed lg:static inset-y-0 left-0 z-40 w-64 shrink-0 border-r border-slate-200 dark:border-slate-800',
          'bg-white dark:bg-slate-925 flex flex-col transition-transform duration-200',
          open ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        <div className="flex items-center gap-2.5 px-5 py-5 border-b border-slate-200 dark:border-slate-800">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-sm">
            <Atom size={20} strokeWidth={2.25} />
          </div>
          <div>
            <p className="text-sm font-bold leading-tight tracking-tight">MaterialMind</p>
            <p className="text-[11px] font-medium text-slate-400 dark:text-slate-500 leading-tight">AI Engineering Assistant</p>
          </div>
        </div>

        <nav className="flex-1 overflow-y-auto scrollbar-thin px-3 py-4 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={onClose}
              className={({ isActive }) =>
                clsx(
                  'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors duration-150',
                  isActive
                    ? 'bg-brand-50 text-brand-700 dark:bg-brand-950 dark:text-brand-300'
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-100'
                )
              }
            >
              <Icon size={18} strokeWidth={2} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-200 dark:border-slate-800 p-3">
          <button
            onClick={toggleTheme}
            className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors duration-150"
          >
            {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
            {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
          </button>
        </div>
      </aside>
    </>
  )
}
