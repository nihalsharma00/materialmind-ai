export function formatNumber(value, decimals = 1) {
  if (value === null || value === undefined) return '—'
  if (typeof value !== 'number') return String(value)
  return value.toLocaleString(undefined, { maximumFractionDigits: decimals, minimumFractionDigits: 0 })
}

export function formatCurrency(value, decimals = 2) {
  if (value === null || value === undefined) return '—'
  return `$${formatNumber(value, decimals)}`
}

export function formatUnit(value, unit, decimals = 1) {
  if (value === null || value === undefined) return '—'
  return `${formatNumber(value, decimals)}${unit ? ' ' + unit : ''}`
}

export const CATEGORY_COLORS = {
  Metal: { bg: 'bg-slate-100 dark:bg-slate-800', text: 'text-slate-700 dark:text-slate-300', dot: '#64748b' },
  Polymer: { bg: 'bg-emerald-100 dark:bg-emerald-900/30', text: 'text-emerald-700 dark:text-emerald-400', dot: '#10b981' },
  Composite: { bg: 'bg-violet-100 dark:bg-violet-900/30', text: 'text-violet-700 dark:text-violet-400', dot: '#8b5cf6' },
  Ceramic: { bg: 'bg-amber-100 dark:bg-amber-900/30', text: 'text-amber-700 dark:text-amber-400', dot: '#f59e0b' },
  'Natural Material': { bg: 'bg-lime-100 dark:bg-lime-900/30', text: 'text-lime-700 dark:text-lime-400', dot: '#84cc16' },
}

export function getCategoryStyle(category) {
  return CATEGORY_COLORS[category] || { bg: 'bg-slate-100 dark:bg-slate-800', text: 'text-slate-700 dark:text-slate-300', dot: '#64748b' }
}

export const COST_TIER_COLORS = {
  Low: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
  Medium: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
  High: 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-400',
  Premium: 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-400',
}

export function scoreToColor(score) {
  if (score === null || score === undefined) return '#94a3b8'
  if (score >= 8) return '#10b981'
  if (score >= 6) return '#84cc16'
  if (score >= 4) return '#f59e0b'
  return '#ef4444'
}

export function truncate(text, maxLength = 120) {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength).trim() + '…'
}

export function formatDate(isoString) {
  if (!isoString) return '—'
  try {
    const d = new Date(isoString)
    return d.toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
  } catch {
    return isoString
  }
}

export function safeJsonParse(value, fallback = null) {
  if (value === null || value === undefined) return fallback
  if (typeof value !== 'string') return value
  try {
    return JSON.parse(value)
  } catch {
    return fallback
  }
}
