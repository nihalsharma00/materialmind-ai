import React, { useState, useEffect } from 'react'
import { GitCompare, X, Bookmark, FileText } from 'lucide-react'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import ComparisonRadarChart from '../components/charts/ComparisonRadarChart.jsx'
import ComparisonBarChart from '../components/charts/ComparisonBarChart.jsx'
import ComparisonTable from '../components/charts/ComparisonTable.jsx'
import { materialsApi, savedApi } from '../api/client.js'
import { useSession } from '../context/SessionContext.jsx'

export default function ComparePage() {
  const { sessionId } = useSession()
  const [allMaterials, setAllMaterials] = useState([])
  const [selectedNames, setSelectedNames] = useState([])
  const [comparison, setComparison] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [saved, setSaved] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    materialsApi.list().then(({ data }) => setAllMaterials(data.items))
  }, [])

  function toggleMaterial(name) {
    setSaved(false)
    setSelectedNames((prev) => {
      if (prev.includes(name)) return prev.filter((n) => n !== name)
      if (prev.length >= 4) return prev
      return [...prev, name]
    })
  }

  async function handleCompare() {
    if (selectedNames.length < 2) return
    setLoading(true)
    setError(null)
    try {
      const { data } = await materialsApi.compare(selectedNames)
      setComparison(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleSave() {
    if (!comparison) return
    try {
      await savedApi.save({
        session_id: sessionId,
        analysis_type: 'comparison',
        title: `Comparison: ${selectedNames.join(' vs ')}`,
        material_names: selectedNames,
        payload: comparison,
      })
      setSaved(true)
    } catch (err) {
      setError(err.message)
    }
  }

  const filteredMaterials = allMaterials.filter((m) => m.name.toLowerCase().includes(searchTerm.toLowerCase()))

  return (
    <div className="mx-auto max-w-5xl px-4 py-6 space-y-6">
      <div className="card p-5">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-bold flex items-center gap-2">
            <GitCompare size={16} className="text-brand-600" />
            Select 2-4 materials to compare
          </h3>
          <span className="text-xs text-slate-400">{selectedNames.length}/4 selected</span>
        </div>

        {selectedNames.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-3">
            {selectedNames.map((name) => (
              <span key={name} className="badge bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 gap-1.5 pr-1">
                {name}
                <button onClick={() => toggleMaterial(name)} className="hover:bg-brand-100 dark:hover:bg-brand-900 rounded-full p-0.5">
                  <X size={12} />
                </button>
              </span>
            ))}
          </div>
        )}

        <input
          type="text"
          placeholder="Filter material list…"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="input-field mb-3"
        />

        <div className="max-h-56 overflow-y-auto scrollbar-thin grid grid-cols-2 sm:grid-cols-3 gap-1.5 pr-1">
          {filteredMaterials.map((m) => (
            <button
              key={m.id}
              onClick={() => toggleMaterial(m.name)}
              disabled={!selectedNames.includes(m.name) && selectedNames.length >= 4}
              className={`text-left rounded-lg px-3 py-2 text-xs font-medium transition-colors duration-150 truncate ${
                selectedNames.includes(m.name)
                  ? 'bg-brand-600 text-white'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700 disabled:opacity-40'
              }`}
              title={m.name}
            >
              {m.name}
            </button>
          ))}
        </div>

        <div className="flex justify-end mt-4">
          <button onClick={handleCompare} disabled={selectedNames.length < 2 || loading} className="btn-primary">
            {loading ? <LoadingSpinner label="Comparing…" size={16} /> : 'Compare Materials'}
          </button>
        </div>
        {error && <p className="text-xs text-rose-600 dark:text-rose-400 mt-2">{error}</p>}
      </div>

      {!comparison && !loading && (
        <EmptyState
          icon={GitCompare}
          title="Pick materials to compare"
          description="Select at least two materials above to see a full engineering and cost comparison with charts."
        />
      )}

      {comparison && (
        <div className="space-y-6 animate-fade-in">
          <div className="card p-5">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-bold">Tradeoff Narrative</h3>
              <button onClick={handleSave} className="btn-ghost text-xs" disabled={saved}>
                <Bookmark size={14} />
                {saved ? 'Saved' : 'Save Comparison'}
              </button>
            </div>
            <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{comparison.narrative}</p>
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-bold mb-3">Relative Property Profile</h3>
            <ComparisonRadarChart metrics={comparison.metrics} materials={comparison.materials} />
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-bold mb-3">Property Breakdown</h3>
            <ComparisonBarChart metrics={comparison.metrics} />
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-bold mb-3 flex items-center gap-2">
              <FileText size={16} className="text-brand-600" />
              Full Comparison Table
            </h3>
            <ComparisonTable metrics={comparison.metrics} materials={comparison.materials} />
          </div>
        </div>
      )}
    </div>
  )
}
