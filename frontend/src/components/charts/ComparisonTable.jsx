import React from 'react'
import { Trophy } from 'lucide-react'
import { formatNumber } from '../../utils/format.js'

export default function ComparisonTable({ metrics, materials }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-800">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-slate-50 dark:bg-slate-850 border-b border-slate-200 dark:border-slate-800">
            <th className="text-left font-semibold px-4 py-3 text-slate-500 dark:text-slate-400 text-xs uppercase tracking-wide">Property</th>
            {materials.map((m) => (
              <th key={m.name} className="text-left font-semibold px-4 py-3 text-slate-700 dark:text-slate-300 whitespace-nowrap">
                {m.name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {metrics.map((metric, idx) => (
            <tr
              key={metric.key}
              className={idx % 2 === 0 ? 'bg-white dark:bg-slate-925' : 'bg-slate-50/50 dark:bg-slate-850/50'}
            >
              <td className="px-4 py-2.5 font-medium text-slate-600 dark:text-slate-400 whitespace-nowrap">
                {metric.label}
                {metric.unit && <span className="text-slate-400 dark:text-slate-500 font-normal"> ({metric.unit})</span>}
              </td>
              {materials.map((m) => {
                const value = metric.values[m.name]
                const isBest = metric.best_material === m.name && value !== null && value !== undefined
                return (
                  <td
                    key={m.name}
                    className={`px-4 py-2.5 tabular-nums whitespace-nowrap ${
                      isBest ? 'font-bold text-emerald-600 dark:text-emerald-400' : 'text-slate-700 dark:text-slate-300'
                    }`}
                  >
                    <span className="inline-flex items-center gap-1">
                      {value === null || value === undefined ? '—' : formatNumber(value, 2)}
                      {isBest && <Trophy size={12} className="text-emerald-500" />}
                    </span>
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
