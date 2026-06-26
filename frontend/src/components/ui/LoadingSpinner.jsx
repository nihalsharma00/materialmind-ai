import React from 'react'
import { Loader2 } from 'lucide-react'

export default function LoadingSpinner({ label = 'Loading…', size = 20, className = '' }) {
  return (
    <div className={`flex items-center justify-center gap-2 text-sm text-slate-500 dark:text-slate-400 ${className}`}>
      <Loader2 size={size} className="animate-spin" />
      {label}
    </div>
  )
}
