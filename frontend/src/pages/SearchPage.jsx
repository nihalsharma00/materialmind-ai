import React, { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search, SlidersHorizontal, X } from 'lucide-react'
import MaterialCard from '../components/materials/MaterialCard.jsx'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import { materialsApi } from '../api/client.js'

const DEFAULT_FILTERS = {
  category: '',
  min_tensile_strength: '',
  max_density: '',
  min_corrosion_resistance: '',
  min_sustainability: '',
  max_cost_per_kg: '',
  min_elastic_modulus: '',
}

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const [query, setQuery] = useState(searchParams.get('q') || '')
  const [filters, setFilters] = useState(DEFAULT_FILTERS)
  const [showFilters, setShowFilters] = useState(false)
  const [results, setResults] = useState([])
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)

  useEffect(() => {
    materialsApi.categories().then(({ data }) => setCategories(data))
  }, [])

  useEffect(() => {
    if (searchParams.get('q')) {
      handleSearch(searchParams.get('q'))
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleSearch(text) {
    const q = (text ?? query).trim()
    setLoading(true)
    setHasSearched(true)
    try {
      if (q) {
        const { data } = await materialsApi.search(q)
        setResults(data.items)
      } else {
        const { data } = await materialsApi.list()
        setResults(data.items)
      }
    } finally {
      setLoading(false)
    }
  }

  async function handleApplyFilters() {
    setLoading(true)
    setHasSearched(true)
    try {
      const payload = {}
      Object.entries(filters).forEach(([k, v]) => {
        if (v !== '' && v !== null) payload[k] = k === 'category' ? v : parseFloat(v)
      })
      if (query.trim()) payload.search_text = query.trim()
      const { data } = await materialsApi.filter(payload)
      setResults(data.items)
    } finally {
      setLoading(false)
    }
  }

  function clearFilters() {
    setFilters(DEFAULT_FILTERS)
  }

  const activeFilterCount = Object.values(filters).filter((v) => v !== '').length

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 space-y-5">
      <div className="card p-4">
        <div className="flex gap-2">
          <div className="relative flex-1">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="Search by name, formula, application, or description…"
              className="input-field pl-9"
            />
          </div>
          <button onClick={() => handleSearch()} className="btn-primary shrink-0">
            Search
          </button>
          <button
            onClick={() => setShowFilters((s) => !s)}
            className={`btn-secondary shrink-0 ${activeFilterCount > 0 ? 'ring-2 ring-brand-400' : ''}`}
          >
            <SlidersHorizontal size={16} />
            Filters {activeFilterCount > 0 && `(${activeFilterCount})`}
          </button>
        </div>

        {showFilters && (
          <div className="mt-4 pt-4 border-t border-slate-200 dark:border-slate-800 grid sm:grid-cols-2 lg:grid-cols-3 gap-3 animate-fade-in">
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Category</label>
              <select
                value={filters.category}
                onChange={(e) => setFilters({ ...filters, category: e.target.value })}
                className="input-field mt-1"
              >
                <option value="">Any</option>
                {categories.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Min Tensile Strength (MPa)</label>
              <input
                type="number"
                value={filters.min_tensile_strength}
                onChange={(e) => setFilters({ ...filters, min_tensile_strength: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 300"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Max Density (g/cm³)</label>
              <input
                type="number"
                value={filters.max_density}
                onChange={(e) => setFilters({ ...filters, max_density: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 3.0"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Min Corrosion Resistance (/10)</label>
              <input
                type="number"
                value={filters.min_corrosion_resistance}
                onChange={(e) => setFilters({ ...filters, min_corrosion_resistance: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 7"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Min Sustainability (/10)</label>
              <input
                type="number"
                value={filters.min_sustainability}
                onChange={(e) => setFilters({ ...filters, min_sustainability: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 6"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Max Cost (USD/kg)</label>
              <input
                type="number"
                value={filters.max_cost_per_kg}
                onChange={(e) => setFilters({ ...filters, max_cost_per_kg: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 10"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-slate-500 dark:text-slate-400">Min Elastic Modulus (GPa)</label>
              <input
                type="number"
                value={filters.min_elastic_modulus}
                onChange={(e) => setFilters({ ...filters, min_elastic_modulus: e.target.value })}
                className="input-field mt-1"
                placeholder="e.g. 100"
              />
            </div>
            <div className="flex items-end gap-2">
              <button onClick={handleApplyFilters} className="btn-primary flex-1">Apply Filters</button>
              <button onClick={clearFilters} className="btn-ghost" aria-label="Clear filters">
                <X size={16} />
              </button>
            </div>
          </div>
        )}
      </div>

      {loading ? (
        <LoadingSpinner label="Searching…" className="py-16" />
      ) : !hasSearched ? (
        <EmptyState
          icon={Search}
          title="Search the material database"
          description="Search by name or use filters to find materials matching specific engineering requirements."
        />
      ) : results.length === 0 ? (
        <EmptyState icon={Search} title="No materials match" description="Try broadening your search terms or filters." />
      ) : (
        <>
          <p className="text-xs text-slate-500 dark:text-slate-400">{results.length} result(s) found</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {results.map((m) => (
              <MaterialCard key={m.id} material={m} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}
