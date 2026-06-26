import React, { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, FlaskConical, ThermometerSun, Zap, Hammer, Leaf, DollarSign, Factory, CheckCircle2, XCircle } from 'lucide-react'
import LoadingSpinner from '../components/ui/LoadingSpinner.jsx'
import ScoreBar from '../components/ui/ScoreBar.jsx'
import Badge from '../components/ui/Badge.jsx'
import { materialsApi } from '../api/client.js'
import { getCategoryStyle, COST_TIER_COLORS, formatUnit, formatCurrency } from '../utils/format.js'

function StatBlock({ label, value, icon: Icon }) {
  return (
    <div className="flex items-start gap-2.5">
      {Icon && <Icon size={16} className="text-slate-400 mt-0.5 shrink-0" />}
      <div>
        <p className="text-[11px] text-slate-400 dark:text-slate-500">{label}</p>
        <p className="text-sm font-semibold tabular-nums">{value}</p>
      </div>
    </div>
  )
}

export default function MaterialDetailPage() {
  const { id } = useParams()
  const [material, setMaterial] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    setLoading(true)
    materialsApi
      .getById(id)
      .then(({ data }) => setMaterial(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <LoadingSpinner label="Loading material…" className="py-20" />
  if (error || !material) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-10 text-center">
        <p className="text-sm text-rose-600 dark:text-rose-400">{error || 'Material not found.'}</p>
        <Link to="/database" className="btn-secondary mt-4 inline-flex">
          <ArrowLeft size={14} /> Back to Database
        </Link>
      </div>
    )
  }

  const catStyle = getCategoryStyle(material.category)
  const costColor = COST_TIER_COLORS[material.cost_tier] || COST_TIER_COLORS.Medium

  return (
    <div className="mx-auto max-w-4xl px-4 py-6 space-y-6">
      <Link to="/database" className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500 hover:text-brand-600 dark:hover:text-brand-400">
        <ArrowLeft size={14} /> Back to Database
      </Link>

      <div className="card p-6">
        <div className="flex items-start justify-between flex-wrap gap-3">
          <div>
            <h2 className="text-xl font-bold">{material.name}</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">{material.formula}</p>
          </div>
          <div className="flex gap-2">
            <Badge className={`${catStyle.bg} ${catStyle.text}`}>{material.category}</Badge>
            {material.cost_tier && <Badge className={costColor}>{material.cost_tier} Cost</Badge>}
          </div>
        </div>
        {material.description && (
          <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed mt-4">{material.description}</p>
        )}
      </div>

      {material.composition && (
        <div className="card p-5">
          <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
            <FlaskConical size={16} className="text-brand-600" />
            Chemical Composition
          </h3>
          <div className="flex flex-wrap gap-2">
            {Object.entries(material.composition).map(([element, pct]) => (
              <div key={element} className="rounded-lg bg-slate-100 dark:bg-slate-800 px-3 py-1.5 text-xs">
                <span className="font-bold">{element}</span>
                <span className="text-slate-500 dark:text-slate-400 ml-1">{pct}%</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid sm:grid-cols-2 gap-6">
        <div className="card p-5 space-y-4">
          <h3 className="text-sm font-bold flex items-center gap-2">
            <Hammer size={16} className="text-slate-600" />
            Mechanical Properties
          </h3>
          <StatBlock label="Density" value={formatUnit(material.density_g_cm3, 'g/cm³', 2)} />
          <StatBlock label="Tensile Strength" value={formatUnit(material.tensile_strength_mpa, 'MPa', 0)} />
          <StatBlock label="Yield Strength" value={formatUnit(material.yield_strength_mpa, 'MPa', 0)} />
          <StatBlock label="Elastic Modulus" value={formatUnit(material.elastic_modulus_gpa, 'GPa', 1)} />
          <StatBlock label="Hardness" value={material.hardness_value ? `${material.hardness_value} ${material.hardness_scale || ''}` : '—'} />
        </div>

        <div className="card p-5 space-y-4">
          <h3 className="text-sm font-bold flex items-center gap-2">
            <ThermometerSun size={16} className="text-orange-500" />
            Thermal & Electrical
          </h3>
          <StatBlock label="Melting Point" value={formatUnit(material.melting_point_c, '°C', 0)} />
          <StatBlock label="Boiling Point" value={formatUnit(material.boiling_point_c, '°C', 0)} />
          <StatBlock label="Thermal Conductivity" value={formatUnit(material.thermal_conductivity_w_mk, 'W/(m·K)', 2)} icon={Zap} />
          <StatBlock label="Electrical Conductivity" value={formatUnit(material.electrical_conductivity_ms_m, 'MS/m', 4)} />
        </div>
      </div>

      <div className="card p-5 space-y-4">
        <h3 className="text-sm font-bold flex items-center gap-2">
          <Leaf size={16} className="text-emerald-600" />
          Qualitative Scores
        </h3>
        <div className="grid sm:grid-cols-2 gap-4">
          <ScoreBar label="Corrosion Resistance" score={material.corrosion_resistance_score} />
          <ScoreBar label="Sustainability" score={material.sustainability_score} />
          <ScoreBar label="Machinability" score={material.machinability_score} />
          <ScoreBar label="Weldability" score={material.weldability_score} />
          <ScoreBar label="Recyclability" score={material.recyclability_score} />
        </div>
      </div>

      <div className="card p-5">
        <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
          <DollarSign size={16} className="text-emerald-600" />
          Cost
        </h3>
        <p className="text-2xl font-bold tabular-nums">{formatCurrency(material.cost_usd_per_kg)}<span className="text-sm font-medium text-slate-400">/kg</span></p>
      </div>

      {material.common_processes?.length > 0 && (
        <div className="card p-5">
          <h3 className="text-sm font-bold flex items-center gap-2 mb-3">
            <Factory size={16} className="text-violet-600" />
            Common Manufacturing Processes
          </h3>
          <div className="flex flex-wrap gap-1.5">
            {material.common_processes.map((p) => (
              <Badge key={p} className="bg-violet-100 dark:bg-violet-900/30 text-violet-700 dark:text-violet-400">{p}</Badge>
            ))}
          </div>
        </div>
      )}

      {material.typical_applications?.length > 0 && (
        <div className="card p-5">
          <h3 className="text-sm font-bold mb-3">Typical Applications</h3>
          <div className="flex flex-wrap gap-1.5">
            {material.typical_applications.map((a) => (
              <Badge key={a} className="bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{a}</Badge>
            ))}
          </div>
        </div>
      )}

      {material.tradeoffs && (
        <div className="grid sm:grid-cols-2 gap-6">
          <div className="card p-5">
            <h3 className="text-sm font-bold flex items-center gap-2 mb-3 text-emerald-600 dark:text-emerald-400">
              <CheckCircle2 size={16} />
              Pros
            </h3>
            <ul className="space-y-2">
              {material.tradeoffs.pros?.map((pro, i) => (
                <li key={i} className="text-xs text-slate-600 dark:text-slate-400 flex gap-2">
                  <span className="text-emerald-500 mt-0.5">•</span> {pro}
                </li>
              ))}
            </ul>
          </div>
          <div className="card p-5">
            <h3 className="text-sm font-bold flex items-center gap-2 mb-3 text-rose-600 dark:text-rose-400">
              <XCircle size={16} />
              Cons
            </h3>
            <ul className="space-y-2">
              {material.tradeoffs.cons?.map((con, i) => (
                <li key={i} className="text-xs text-slate-600 dark:text-slate-400 flex gap-2">
                  <span className="text-rose-500 mt-0.5">•</span> {con}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  )
}
