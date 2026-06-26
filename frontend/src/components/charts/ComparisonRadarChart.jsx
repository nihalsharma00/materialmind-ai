import React from 'react'
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Legend,
  Tooltip,
} from 'recharts'

const SERIES_COLORS = ['#2aa4f7', '#f59e0b', '#10b981', '#8b5cf6', '#ef4444', '#06b6d4']

// Normalizes each metric to a 0-100 scale relative to the max value across
// compared materials, so properties with very different units (GPa vs MPa
// vs g/cm3) can be plotted together meaningfully.
function buildRadarData(metrics, materials) {
  const radarMetricKeys = [
    'tensile_strength_mpa',
    'elastic_modulus_gpa',
    'corrosion_resistance_score',
    'sustainability_score',
    'machinability_score',
  ]

  return metrics
    .filter((m) => radarMetricKeys.includes(m.key))
    .map((metric) => {
      const rawValues = Object.values(metric.values).filter((v) => v !== null && v !== undefined)
      const max = rawValues.length ? Math.max(...rawValues) : 1

      const point = { metric: metric.label }
      materials.forEach((mat) => {
        const raw = metric.values[mat.name]
        point[mat.name] = raw === null || raw === undefined ? 0 : Math.round((raw / max) * 100)
      })
      return point
    })
}

export default function ComparisonRadarChart({ metrics, materials }) {
  const data = buildRadarData(metrics, materials)

  return (
    <ResponsiveContainer width="100%" height={360}>
      <RadarChart data={data} margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
        <PolarGrid stroke="currentColor" className="text-slate-200 dark:text-slate-700" />
        <PolarAngleAxis dataKey="metric" tick={{ fontSize: 11, fill: 'currentColor' }} className="text-slate-600 dark:text-slate-400" />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
        {materials.map((mat, i) => (
          <Radar
            key={mat.name}
            name={mat.name}
            dataKey={mat.name}
            stroke={SERIES_COLORS[i % SERIES_COLORS.length]}
            fill={SERIES_COLORS[i % SERIES_COLORS.length]}
            fillOpacity={0.18}
            strokeWidth={2}
          />
        ))}
        <Tooltip
          contentStyle={{ borderRadius: 8, fontSize: 12, border: '1px solid #e2e8f0' }}
          formatter={(value) => `${value}/100 (relative)`}
        />
        <Legend wrapperStyle={{ fontSize: 12 }} />
      </RadarChart>
    </ResponsiveContainer>
  )
}
