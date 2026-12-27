import { useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Loader2, Sparkles } from 'lucide-react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

const PIE_COLORS = ['#2563eb', '#e2e8f0']

export function SkillGapPage() {
  const [data, setData] = useState(null)
  const [selectedCareer, setSelectedCareer] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadGap = async (career = '') => {
    setLoading(true)
    setError('')
    try {
      const qs = career ? `?career=${encodeURIComponent(career)}` : ''
      const res = await apiRequest(`/skill-gap${qs}`)
      setData(res)
      setSelectedCareer(res.career_goal)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadGap()
  }, [])

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">AI Skill Gap Analysis</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Compare your current tracked skills against the core expectations of your target career.
          </p>
        </div>
        {data && (
          <select
            className="input-field sm:w-64"
            value={selectedCareer}
            onChange={(e) => loadGap(e.target.value)}
          >
            {data.available_careers.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        )}
      </div>

      {data && <DemoBanner message={data.notice} />}

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>
      )}

      {loading || !data ? (
        <div className="flex h-64 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : (
        <>
          {/* Summary + Charts */}
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="card p-6 flex flex-col justify-between">
              <div>
                <p className="text-xs font-bold uppercase tracking-wide text-brand-600 dark:text-brand-400">
                  Target Readiness Score
                </p>
                <p className="mt-2 font-display text-5xl font-extrabold text-slate-900 dark:text-white">
                  {data.readiness_score}%
                </p>
                <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">{data.summary}</p>
              </div>
              <div className="mt-5 h-44 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data.chart_data}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={45}
                      outerRadius={70}
                      paddingAngle={4}
                    >
                      {data.chart_data.map((entry, idx) => (
                        <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card p-6 lg:col-span-2 flex flex-col justify-between">
              <div>
                <h2 className="font-bold text-slate-900 dark:text-white">Proficiency Distribution</h2>
                <p className="text-xs text-slate-500 dark:text-slate-400 mb-4">
                  Your skills categorized as Beginner, Intermediate, and Advanced
                </p>
              </div>
              <div className="h-60 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.proficiency_breakdown} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" opacity={0.4} />
                    <XAxis dataKey="level" stroke="#94a3b8" tick={{ fontSize: 12 }} />
                    <YAxis allowDecimals={false} stroke="#94a3b8" tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="count" name="Skills" fill="#7c3aed" radius={[10, 10, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Existing vs Missing Skills */}
          <div className="grid gap-6 md:grid-cols-2">
            <div className="card p-6">
              <h2 className="font-bold text-emerald-700 dark:text-emerald-400 flex items-center gap-2 mb-4">
                <CheckCircle2 className="h-5 w-5" /> Existing Skills ({data.existing_skills.length})
              </h2>
              <div className="flex flex-wrap gap-2">
                {data.existing_skills.length === 0 ? (
                  <p className="text-sm text-slate-400">No matching skills logged yet. Update your profile or upload a resume.</p>
                ) : (
                  data.existing_skills.map((s) => (
                    <span
                      key={s.skill}
                      className="badge bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800 py-1 px-3"
                    >
                      {s.skill} • {s.proficiency}
                    </span>
                  ))
                )}
              </div>
            </div>

            <div className="card p-6">
              <h2 className="font-bold text-amber-700 dark:text-amber-400 flex items-center gap-2 mb-4">
                <AlertTriangle className="h-5 w-5" /> Missing Skills ({data.missing_skills.length})
              </h2>
              <div className="flex flex-wrap gap-2">
                {data.missing_skills.length === 0 ? (
                  <p className="text-sm text-emerald-600">You cover every core required skill for {data.career_goal}!</p>
                ) : (
                  data.missing_skills.map((s) => (
                    <span
                      key={s}
                      className="badge bg-amber-50 text-amber-800 border border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800 py-1 px-3"
                    >
                      {s}
                    </span>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Proficiency Columns */}
          <div className="grid gap-4 md:grid-cols-3">
            {[
              { title: 'Beginner Level', items: data.beginner_skills, tone: 'text-sky-600 dark:text-sky-400' },
              { title: 'Intermediate Level', items: data.intermediate_skills, tone: 'text-brand-600 dark:text-brand-400' },
              { title: 'Advanced Level', items: data.advanced_skills, tone: 'text-accent-600 dark:text-accent-400' },
            ].map((col) => (
              <div key={col.title} className="card p-5">
                <h3 className={`text-sm font-bold ${col.tone} mb-3`}>{col.title} ({col.items.length})</h3>
                <div className="flex flex-wrap gap-1.5">
                  {col.items.length === 0 ? (
                    <span className="text-xs text-slate-400">None yet</span>
                  ) : (
                    col.items.map((sk) => (
                      <span key={sk} className="badge bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {sk}
                      </span>
                    ))
                  )}
                </div>
              </div>
            ))}
          </div>

          {/* Priority Recommendations */}
          <div className="card p-6 space-y-4">
            <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-accent-500" /> Priority Recommendations to Close Gaps
            </h2>
            <div className="grid gap-3 md:grid-cols-2">
              {data.recommendations.map((rec, i) => (
                <div key={i} className="rounded-xl border border-slate-200/80 p-4 dark:border-slate-800">
                  <div className="flex items-center justify-between gap-2 mb-1.5">
                    <span className="font-semibold text-sm text-slate-900 dark:text-white">{rec.skill}</span>
                    <span
                      className={`badge ${
                        rec.priority === 'High'
                          ? 'bg-rose-100 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300'
                          : 'bg-blue-100 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300'
                      }`}
                    >
                      {rec.priority} Priority
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">{rec.action_plan}</p>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
