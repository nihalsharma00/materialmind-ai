import React, { useState } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts'

const BAR_COLORS = ['#2aa4f7', '#f59e0b', '#10b981', '#8b5cf6', '#ef4444', '#06b6d4']

export default function ComparisonBarChart({ metrics }) {
  const chartableMetrics = metrics.filter((m) => Object.values(m.values).some((v) => v !== null && v !== undefined))
  const [selectedKey, setSelectedKey] = useState(chartableMetrics[0]?.key)

  const activeMetric = chartableMetrics.find((m) => m.key === selectedKey) || chartableMetrics[0]
  if (!activeMetric) return null

  const data = Object.entries(activeMetric.values)
    .filter(([, v]) => v !== null && v !== undefined)
    .map(([name, value]) => ({ name, value }))

  return (
    <div>
      <div className="flex flex-wrap gap-1.5 mb-4">
        {chartableMetrics.map((m) => (
          <button
            key={m.key}
            onClick={() => setSelectedKey(m.key)}
            className={`rounded-full px-3 py-1 text-xs font-medium transition-colors duration-150 ${
              m.key === activeMetric.key
                ? 'bg-brand-600 text-white'
                : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700'
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data} margin={{ top: 10, right: 20, bottom: 10, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" className="text-slate-200 dark:text-slate-700" stroke="currentColor" opacity={0.3} />
          <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-15} textAnchor="end" height={60} />
          <YAxis tick={{ fontSize: 11 }} label={{ value: activeMetric.unit || '', angle: -90, position: 'insideLeft', fontSize: 11 }} />
          <Tooltip
            contentStyle={{ borderRadius: 8, fontSize: 12, border: '1px solid #e2e8f0' }}
            formatter={(value) => [`${value} ${activeMetric.unit || ''}`, activeMetric.label]}
          />
          <Bar dataKey="value" radius={[6, 6, 0, 0]}>
            {data.map((entry, i) => (
              <Cell key={entry.name} fill={BAR_COLORS[i % BAR_COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <p className="text-center text-xs text-slate-400 dark:text-slate-500 mt-1">
        {activeMetric.higher_is_better ? 'Higher is generally better' : 'Lower is generally better'} for this property.
      </p>
    </div>
  )
}
