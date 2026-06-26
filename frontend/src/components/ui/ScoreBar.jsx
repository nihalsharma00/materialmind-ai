import React from 'react'
import { scoreToColor } from '../../utils/format.js'

export default function ScoreBar({ label, score, max = 10 }) {
  const pct = score === null || score === undefined ? 0 : Math.min(100, (score / max) * 100)
  const color = scoreToColor(score)

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-xs">
        <span className="font-medium text-slate-600 dark:text-slate-400">{label}</span>
        <span className="font-semibold tabular-nums text-slate-700 dark:text-slate-300">
          {score === null || score === undefined ? '—' : `${score}/${max}`}
        </span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-300"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
    </div>
  )
}
