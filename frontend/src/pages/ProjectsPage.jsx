import { useEffect, useState } from 'react'
import { FolderGit2, Loader2, Sparkles, Trash2 } from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

const CAREERS = [
  'Full Stack Developer',
  'Software Developer',
  'Data Analyst',
  'AI/ML Engineer',
  'Embedded Systems Engineer',
  'Cybersecurity Engineer',
  'Cloud Engineer',
  'UI/UX Designer',
]

const DIFF_COLORS = {
  Beginner: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300',
  Intermediate: 'bg-blue-100 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300',
  Advanced: 'bg-purple-100 text-purple-700 dark:bg-purple-950/60 dark:text-purple-300',
}

export function ProjectsPage() {
  const [projects, setProjects] = useState([])
  const [careerGoal, setCareerGoal] = useState('Full Stack Developer')
  const [difficultyFocus, setDifficultyFocus] = useState('All')
  const [filterDiff, setFilterDiff] = useState('All')
  const [notice, setNotice] = useState('')
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([apiRequest('/projects'), apiRequest('/profile')])
      .then(([pData, prof]) => {
        setProjects(pData.projects || [])
        if (prof.preferred_career) setCareerGoal(prof.preferred_career)
        if (pData.projects?.some((p) => p.is_demo_mode)) {
          setNotice('Showing Demo Mode project ideas. Add GEMINI_API_KEY in backend/.env for live Gemini ideas.')
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const handleGenerate = async (e) => {
    e.preventDefault()
    setGenerating(true)
    setError('')
    try {
      const res = await apiRequest('/projects/recommend', {
        method: 'POST',
        body: JSON.stringify({ career_goal: careerGoal, difficulty_focus: difficultyFocus }),
      })
      const reloaded = await apiRequest('/projects')
      setProjects(reloaded.projects || [])
      setNotice(res.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  const handleStatus = async (id, status) => {
    try {
      const updated = await apiRequest(`/projects/${id}/status`, {
        method: 'PATCH',
        body: JSON.stringify({ status }),
      })
      setProjects((prev) => prev.map((p) => (p.id === id ? updated : p)))
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/projects/${id}`, { method: 'DELETE' })
      setProjects((prev) => prev.filter((p) => p.id !== id))
    } catch (err) {
      setError(err.message)
    }
  }

  const shown = filterDiff === 'All' ? projects : projects.filter((p) => p.difficulty === filterDiff)

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">AI Project Recommendations</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Practical beginner, intermediate, and advanced portfolio projects matched to your target role.
        </p>
      </div>

      <DemoBanner message={notice} />

      <form onSubmit={handleGenerate} className="card p-5 grid gap-4 md:grid-cols-4 items-end">
        <div className="md:col-span-2">
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Target Career</label>
          <select className="input-field" value={careerGoal} onChange={(e) => setCareerGoal(e.target.value)}>
            {CAREERS.map((c) => <option key={c}>{c}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Difficulty Focus</label>
          <select className="input-field" value={difficultyFocus} onChange={(e) => setDifficultyFocus(e.target.value)}>
            <option>All</option>
            <option>Beginner</option>
            <option>Intermediate</option>
            <option>Advanced</option>
          </select>
        </div>
        <button type="submit" disabled={generating} className="btn-primary h-[42px]">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {generating ? 'Generating...' : 'Get Project Ideas'}
        </button>
      </form>

      {error && <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>}

      {projects.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {['All', 'Beginner', 'Intermediate', 'Advanced'].map((lvl) => (
            <button
              key={lvl}
              onClick={() => setFilterDiff(lvl)}
              className={`rounded-xl px-3.5 py-1.5 text-xs font-semibold border transition ${
                filterDiff === lvl
                  ? 'bg-brand-600 text-white border-brand-600'
                  : 'bg-white text-slate-600 border-slate-200 dark:bg-slate-900 dark:border-slate-700 dark:text-slate-300'
              }`}
            >
              {lvl}
            </button>
          ))}
        </div>
      )}

      {loading ? (
        <div className="flex h-60 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : shown.length === 0 ? (
        <div className="card p-12 text-center space-y-3">
          <FolderGit2 className="h-10 w-10 text-brand-500 mx-auto" />
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">No project ideas yet</h3>
          <p className="text-sm text-slate-500">Click <strong>Get Project Ideas</strong> to populate your portfolio queue.</p>
        </div>
      ) : (
        <div className="grid gap-5 md:grid-cols-2">
          {shown.map((p) => (
            <div key={p.id} className="card p-6 flex flex-col gap-3.5">
              <div className="flex items-start justify-between gap-2">
                <div className="space-y-1">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className={`badge ${DIFF_COLORS[p.difficulty] || DIFF_COLORS.Intermediate}`}>{p.difficulty}</span>
                    <span className="text-[11px] text-slate-400">{p.career_goal}</span>
                  </div>
                  <h2 className="font-display text-lg font-bold text-slate-900 dark:text-white">{p.title}</h2>
                </div>
                <button onClick={() => handleDelete(p.id)} className="text-slate-400 hover:text-rose-500 p-1">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>

              <div className="text-xs space-y-2 text-slate-600 dark:text-slate-300">
                <p><strong>Problem:</strong> {p.problem_statement}</p>
                <p>{p.description}</p>
                <p><strong>Expected Outcome:</strong> {p.expected_outcome}</p>
              </div>

              <div>
                <p className="text-[11px] font-bold uppercase tracking-wide text-slate-500 mb-1">Technologies</p>
                <div className="flex flex-wrap gap-1.5">
                  {p.technologies.map((t) => (
                    <span key={t} className="badge bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300">{t}</span>
                  ))}
                </div>
              </div>

              <div>
                <p className="text-[11px] font-bold uppercase tracking-wide text-slate-500 mb-1">Skills Gained</p>
                <p className="text-xs text-brand-700 dark:text-brand-300">{p.skills_gained.join(' • ')}</p>
              </div>

              <div className="mt-auto pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between gap-2">
                <span className="text-xs font-medium text-slate-500">Status</span>
                <select
                  value={p.status}
                  onChange={(e) => handleStatus(p.id, e.target.value)}
                  className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold dark:border-slate-700 dark:bg-slate-800"
                >
                  <option value="suggested">Suggested</option>
                  <option value="in_progress">In Progress</option>
                  <option value="completed">Completed</option>
                </select>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
