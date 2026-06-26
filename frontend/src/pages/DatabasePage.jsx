import React, { useState, useEffect } from 'react'
import { Database } from 'lucide-react'
import MaterialCard from '../components/materials/MaterialCard.jsx'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import { materialsApi } from '../api/client.js'

export default function DatabasePage() {
  const [materials, setMaterials] = useState([])
  const [categories, setCategories] = useState([])
  const [activeCategory, setActiveCategory] = useState('All')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([materialsApi.list(), materialsApi.categories()])
      .then(([matRes, catRes]) => {
        setMaterials(matRes.data.items)
        setCategories(catRes.data)
      })
      .finally(() => setLoading(false))
  }, [])

  const filtered = activeCategory === 'All' ? materials : materials.filter((m) => m.category === activeCategory)

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <p className="text-sm text-slate-500 dark:text-slate-400">
          <span className="font-semibold text-slate-700 dark:text-slate-300">{materials.length}</span> materials in the database
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {['All', ...categories].map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`rounded-full px-4 py-1.5 text-xs font-semibold transition-colors duration-150 ${
              activeCategory === cat
                ? 'bg-brand-600 text-white'
                : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {loading ? (
        <LoadingSpinner label="Loading materials…" className="py-16" />
      ) : filtered.length === 0 ? (
        <EmptyState icon={Database} title="No materials found" description="Try a different category." />
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((m) => (
            <MaterialCard key={m.id} material={m} />
          ))}
        </div>
      )}
    </div>
  )
}
