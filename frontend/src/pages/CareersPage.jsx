import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Briefcase,
  CheckCircle2,
  ExternalLink,
  Loader2,
  Map,
  Sparkles,
  Wrench,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

export function CareersPage() {
  const navigate = useNavigate()
  const [recommendations, setRecommendations] = useState([])
  const [disclaimer, setDisclaimer] = useState('')
  const [notice, setNotice] = useState('')
  const [extraContext, setExtraContext] = useState('')
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [selecting, setSelecting] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    apiRequest('/careers')
      .then((data) => {
        setRecommendations(data.recommendations || [])
        setDisclaimer(data.disclaimer || '')
        if (data.recommendations?.some((r) => r.is_demo_mode)) {
          setNotice('Showing Demo Mode sample recommendations. Add GEMINI_API_KEY in backend/.env for live Gemini analysis.')
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const handleGenerate = async () => {
    setGenerating(true)
    setError('')
    try {
      const data = await apiRequest('/careers/recommend', {
        method: 'POST',
        body: JSON.stringify({ additional_context: extraContext }),
      })
      setRecommendations(data.recommendations || [])
      setNotice(data.notice || '')
      setDisclaimer(data.disclaimer || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  const handleSelect = async (title) => {
    setSelecting(title)
    setError('')
    try {
      await apiRequest('/careers/select', {
        method: 'POST',
        body: JSON.stringify({ career_title: title }),
      })
      setRecommendations((prev) => prev.map((r) => ({ ...r, is_selected: r.career_title === title })))
    } catch (err) {
      setError(err.message)
    } finally {
      setSelecting('')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">AI Career Recommendations</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Explore career paths aligned with your profile, skills, and interests.
          </p>
        </div>
        <button onClick={handleGenerate} disabled={generating} className="btn-primary shrink-0">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {generating ? 'Analyzing Profile...' : 'Generate Career Matches'}
        </button>
      </div>

      <DemoBanner message={notice} />

      <div className="card p-4 sm:p-5">
        <label className="block text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2">
          Optional context for better matching
        </label>
        <input
          type="text"
          className="input-field"
          placeholder="e.g. I enjoy building mobile apps, working with hardware, or solving data puzzles..."
          value={extraContext}
          onChange={(e) => setExtraContext(e.target.value)}
        />
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/50 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex h-60 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : recommendations.length === 0 ? (
        <div className="card p-12 text-center space-y-3">
          <Briefcase className="h-10 w-10 text-brand-500 mx-auto" />
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">No career recommendations yet</h3>
          <p className="text-sm text-slate-500 max-w-md mx-auto">
            Click <strong>Generate Career Matches</strong> to analyze your profile and discover suitable roles.
          </p>
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          {recommendations.map((rec) => (
            <div
              key={rec.id}
              className={`card p-6 flex flex-col gap-4 ${
                rec.is_selected ? 'ring-2 ring-brand-500 border-brand-400' : ''
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <h2 className="font-display text-xl font-bold text-slate-900 dark:text-white">
                      {rec.career_title}
                    </h2>
                    {rec.is_selected && (
                      <span className="badge bg-emerald-100 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300">
                        <CheckCircle2 className="h-3 w-3" /> Selected Goal
                      </span>
                    )}
                  </div>
                  <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{rec.description}</p>
                </div>
                <div className="shrink-0 text-right">
                  <span className="inline-flex items-center rounded-xl bg-gradient-to-br from-brand-600 to-accent-600 px-3 py-1.5 text-sm font-bold text-white">
                    {rec.match_score}%
                  </span>
                  <p className="text-[10px] text-slate-400 mt-1">Match</p>
                </div>
              </div>

              <div className="rounded-xl bg-brand-50/70 p-3.5 text-xs leading-relaxed text-slate-700 dark:bg-brand-950/30 dark:text-slate-300">
                <strong className="text-brand-700 dark:text-brand-300">Why recommended: </strong>
                {rec.reason}
              </div>

              <div className="space-y-3 text-xs">
                <div>
                  <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1.5">Required Skills</p>
                  <div className="flex flex-wrap gap-1.5">
                    {rec.required_skills.map((s) => (
                      <span key={s} className="badge bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Languages</p>
                    <p className="text-slate-600 dark:text-slate-400">{rec.programming_languages.join(', ')}</p>
                  </div>
                  <div>
                    <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1 flex items-center gap-1">
                      <Wrench className="h-3 w-3" /> Tools & Tech
                    </p>
                    <p className="text-slate-600 dark:text-slate-400">{rec.tools_technologies.join(', ')}</p>
                  </div>
                </div>

                <div>
                  <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Suggested Projects</p>
                  <ul className="list-disc pl-4 space-y-0.5 text-slate-600 dark:text-slate-400">
                    {rec.suggested_projects.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </div>

                <div>
                  <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Possible Roles</p>
                  <p className="text-slate-600 dark:text-slate-400">{rec.possible_roles.join(' • ')}</p>
                </div>

                {rec.learning_resources?.length > 0 && (
                  <div>
                    <p className="font-semibold text-slate-700 dark:text-slate-200 mb-1">Learning Resources</p>
                    <div className="flex flex-wrap gap-2">
                      {rec.learning_resources.map((res, idx) => (
                        <a
                          key={idx}
                          href={res.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 text-brand-600 hover:underline dark:text-brand-400"
                        >
                          {res.title} <ExternalLink className="h-3 w-3" />
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className="mt-auto pt-3 border-t border-slate-100 dark:border-slate-800 flex flex-wrap gap-2">
                <button
                  onClick={() => handleSelect(rec.career_title)}
                  disabled={selecting === rec.career_title || rec.is_selected}
                  className={rec.is_selected ? 'btn-secondary flex-1 opacity-75' : 'btn-primary flex-1'}
                >
                  {selecting === rec.career_title ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <CheckCircle2 className="h-4 w-4" />
                  )}
                  {rec.is_selected ? 'Active Target Career' : 'Set as Target Career'}
                </button>
                <button
                  onClick={async () => {
                    await handleSelect(rec.career_title)
                    navigate('/roadmap')
                  }}
                  className="btn-secondary"
                >
                  <Map className="h-4 w-4" /> Roadmap
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {disclaimer && (
        <p className="text-xs text-slate-500 dark:text-slate-400 text-center italic">{disclaimer}</p>
      )}
    </div>
  )
}
