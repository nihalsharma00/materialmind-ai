import React, { useState } from 'react'
import { Wrench, Sparkles, Trophy, DollarSign, Factory, ListChecks, Bookmark } from 'lucide-react'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import EmptyState from '../components/ui/EmptyState.jsx'
import { analysisApi, savedApi } from '../api/client.js'
import { useSession } from '../context/SessionContext.jsx'
import { formatCurrency } from '../utils/format.js'

const EXAMPLES = [
  'I want to manufacture a bicycle frame',
  'A lightweight drone frame for aerial photography',
  'Cookware for high-temperature stovetop use',
  'A marine boat propeller shaft',
]

function ScorePill({ score }) {
  let color = 'bg-rose-100 text-rose-700 dark:bg-rose-900/30 dark:text-rose-400'
  if (score >= 80) color = 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400'
  else if (score >= 60) color = 'bg-lime-100 text-lime-700 dark:bg-lime-900/30 dark:text-lime-400'
  else if (score >= 40) color = 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
  return <span className={`badge ${color} font-bold tabular-nums`}>{score}/100</span>
}

export default function ProductAnalysisPage() {
  const { sessionId } = useSession()
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [saved, setSaved] = useState(false)

  async function handleAnalyze(text) {
    const desc = (text ?? description).trim()
    if (!desc) return
    setDescription(desc)
    setLoading(true)
    setError(null)
    setSaved(false)
    try {
      const { data } = await analysisApi.analyzeProduct(desc, sessionId)
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleSave() {
    if (!result) return
    try {
      await savedApi.save({
        session_id: sessionId,
        analysis_type: 'recommendation',
        title: description.slice(0, 100),
        material_names: result.recommended_materials.map((m) => m.name),
        payload: result,
      })
      setSaved(true)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-6 space-y-6">
      <div className="card p-5">
        <label className="text-sm font-semibold flex items-center gap-2 mb-2">
          <Wrench size={16} className="text-brand-600" />
          Describe what you want to manufacture
        </label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="e.g. I want to manufacture a bicycle frame that's lightweight and affordable for mass production"
          rows={3}
          className="input-field resize-none"
        />
        <div className="flex flex-wrap gap-1.5 mt-3">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              onClick={() => handleAnalyze(ex)}
              className="rounded-full bg-slate-100 dark:bg-slate-800 px-3 py-1 text-xs text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
            >
              {ex}
            </button>
          ))}
        </div>
        <div className="flex justify-end mt-4">
          <button onClick={() => handleAnalyze()} disabled={loading || !description.trim()} className="btn-primary">
            {loading ? <LoadingSpinner label="Analyzing…" size={16} /> : <><Sparkles size={16} /> Analyze Product</>}
          </button>
        </div>
        {error && <p className="text-xs text-rose-600 dark:text-rose-400 mt-2">{error}</p>}
      </div>

      {!result && !loading && (
        <EmptyState
          icon={Factory}
          title="No analysis yet"
          description="Describe a product above and MaterialMind AI will extract engineering requirements, recommend materials, and estimate cost."
        />
      )}

      {result && (
        <div className="space-y-6 animate-fade-in">
          <div className="card p-5">
            <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
              <ListChecks size={16} className="text-brand-600" />
              Extracted Requirements
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {Object.keys(result.extracted_requirements).map((req) => (
                <span key={req} className="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                  {req.replace(/_/g, ' ')}
                </span>
              ))}
            </div>
          </div>

          <div className="card p-5">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold flex items-center gap-2">
                <Trophy size={16} className="text-amber-500" />
                Recommended Materials
              </h3>
              <button onClick={handleSave} className="btn-ghost text-xs" disabled={saved}>
                <Bookmark size={14} />
                {saved ? 'Saved' : 'Save Analysis'}
              </button>
            </div>
            <div className="space-y-3">
              {result.recommended_materials.map((mat, i) => (
                <div key={mat.name} className="flex items-start gap-3 rounded-lg border border-slate-200 dark:border-slate-800 p-3">
                  <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 dark:bg-slate-800 text-xs font-bold text-slate-500">
                    {i + 1}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <p className="font-semibold text-sm">{mat.name}</p>
                      <div className="flex items-center gap-2">
                        <ScorePill score={mat.fit_score} />
                        {mat.estimated_cost_usd_per_kg && (
                          <span className="text-xs text-slate-500 dark:text-slate-400">{formatCurrency(mat.estimated_cost_usd_per_kg)}/kg</span>
                        )}
                      </div>
                    </div>
                    <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{mat.rationale}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card p-5">
            <h3 className="text-sm font-bold mb-2">Tradeoff Summary</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{result.tradeoff_summary}</p>
          </div>

          <div className="grid sm:grid-cols-2 gap-6">
            <div className="card p-5">
              <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
                <DollarSign size={16} className="text-emerald-600" />
                Cost Estimate
              </h3>
              <div className="space-y-2">
                {Object.entries(result.estimated_cost_breakdown).map(([name, cost]) => (
                  <div key={name} className="flex justify-between text-xs">
                    <span className="text-slate-600 dark:text-slate-400">{name}</span>
                    <span className="font-semibold tabular-nums">{formatCurrency(cost.cost_usd_per_kg)}/kg</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="card p-5">
              <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
                <Factory size={16} className="text-violet-600" />
                Manufacturing Recommendations
              </h3>
              <ul className="space-y-2 text-xs text-slate-600 dark:text-slate-400 list-disc list-inside">
                {result.manufacturing_recommendations.map((rec, i) => (
                  <li key={i}>{rec}</li>
                ))}
              </ul>
            </div>
          </div>

          {result.alternatives_considered?.length > 0 && (
            <div className="card p-5">
              <h3 className="text-sm font-bold mb-2">Other Alternatives Considered</h3>
              <div className="flex flex-wrap gap-1.5">
                {result.alternatives_considered.map((name) => (
                  <span key={name} className="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">{name}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
