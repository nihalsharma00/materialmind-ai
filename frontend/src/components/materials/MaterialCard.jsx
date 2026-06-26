import React from 'react'
import { Link } from 'react-router-dom'
import { getCategoryStyle, COST_TIER_COLORS, formatUnit, formatCurrency } from '../../utils/format.js'
import Badge from '../ui/Badge.jsx'

export default function MaterialCard({ material, onToggleSelect, selected, selectable = false }) {
  const catStyle = getCategoryStyle(material.category)
  const costColor = COST_TIER_COLORS[material.cost_tier] || COST_TIER_COLORS.Medium

  return (
    <div
      className={`card p-4 flex flex-col gap-3 transition-all duration-150 hover:shadow-md ${
        selected ? 'ring-2 ring-brand-500' : ''
      }`}
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <Link to={`/material/${material.id}`} className="font-bold text-sm leading-tight hover:text-brand-600 dark:hover:text-brand-400 transition-colors">
            {material.name}
          </Link>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{material.subcategory || material.category}</p>
        </div>
        {selectable && (
          <input
            type="checkbox"
            checked={!!selected}
            onChange={() => onToggleSelect?.(material)}
            className="mt-0.5 h-4 w-4 rounded border-slate-300 dark:border-slate-600 text-brand-600 focus:ring-brand-500"
          />
        )}
      </div>

      <div className="flex flex-wrap items-center gap-1.5">
        <Badge className={`${catStyle.bg} ${catStyle.text}`}>{material.category}</Badge>
        {material.cost_tier && <Badge className={costColor}>{material.cost_tier} Cost</Badge>}
      </div>

      <div className="grid grid-cols-2 gap-2 text-xs">
        <div>
          <p className="text-slate-400 dark:text-slate-500">Density</p>
          <p className="font-semibold tabular-nums">{formatUnit(material.density_g_cm3, 'g/cm³', 2)}</p>
        </div>
        <div>
          <p className="text-slate-400 dark:text-slate-500">Tensile Strength</p>
          <p className="font-semibold tabular-nums">{formatUnit(material.tensile_strength_mpa, 'MPa', 0)}</p>
        </div>
        <div>
          <p className="text-slate-400 dark:text-slate-500">Cost</p>
          <p className="font-semibold tabular-nums">{formatCurrency(material.cost_usd_per_kg)}/kg</p>
        </div>
        <div>
          <p className="text-slate-400 dark:text-slate-500">Sustainability</p>
          <p className="font-semibold tabular-nums">{formatUnit(material.sustainability_score, '/10', 1)}</p>
        </div>
      </div>

      {material.description && (
        <p className="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">{material.description}</p>
      )}
    </div>
  )
}
