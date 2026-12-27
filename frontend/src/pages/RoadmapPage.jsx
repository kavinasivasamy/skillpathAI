import { useEffect, useState } from 'react'
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Circle,
  Clock,
  ExternalLink,
  Loader2,
  Map,
  Sparkles,
  Trash2,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

const CAREER_LIST = [
  'Full Stack Developer',
  'Software Developer',
  'Data Analyst',
  'AI/ML Engineer',
  'Embedded Systems Engineer',
  'Cybersecurity Engineer',
  'Cloud Engineer',
  'UI/UX Designer',
]

export function RoadmapPage() {
  const [roadmaps, setRoadmaps] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [expandedTopic, setExpandedTopic] = useState(null)
  const [notice, setNotice] = useState('')
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')

  const [form, setForm] = useState({
    career_goal: 'Full Stack Developer',
    knowledge_level: 'Beginner',
    available_hours_per_week: 10,
  })

  const load = async () => {
    try {
      const [rmData, profData] = await Promise.all([apiRequest('/roadmaps'), apiRequest('/profile')])
      const list = rmData.roadmaps || []
      setRoadmaps(list)
      if (list.length > 0 && !activeId) {
        const active = list.find((r) => r.is_active) || list[0]
        setActiveId(active.id)
        if (active.topics?.length) setExpandedTopic(active.topics[0].id)
      }
      setForm((prev) => ({
        ...prev,
        career_goal: profData.preferred_career || prev.career_goal,
        knowledge_level: profData.knowledge_level || prev.knowledge_level,
        available_hours_per_week: Math.max(2, Math.round((profData.daily_hours || 2) * 5)),
      }))
      if (list.some((r) => r.is_demo_mode)) {
        setNotice('Showing Demo Mode personalized roadmap. Configure GEMINI_API_KEY in backend/.env for live Gemini generation.')
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const activeRoadmap = roadmaps.find((r) => r.id === activeId) || roadmaps[0]

  const handleGenerate = async (e) => {
    e.preventDefault()
    setGenerating(true)
    setError('')
    try {
      const created = await apiRequest('/roadmaps/generate', {
        method: 'POST',
        body: JSON.stringify({
          career_goal: form.career_goal,
          knowledge_level: form.knowledge_level,
          available_hours_per_week: Number(form.available_hours_per_week),
        }),
      })
      setRoadmaps((prev) => [created, ...prev.map((r) => ({ ...r, is_active: false }))])
      setActiveId(created.id)
      setExpandedTopic(created.topics?.[0]?.id || null)
      setNotice(created.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  const handleToggleTopic = async (roadmapId, topic) => {
    try {
      const updated = await apiRequest(`/roadmaps/${roadmapId}/topics/${topic.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ is_completed: !topic.is_completed, time_spent_minutes: !topic.is_completed ? 45 : 0 }),
      })
      setRoadmaps((prev) => prev.map((r) => (r.id === roadmapId ? updated : r)))
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/roadmaps/${id}`, { method: 'DELETE' })
      const next = roadmaps.filter((r) => r.id !== id)
      setRoadmaps(next)
      setActiveId(next[0]?.id || null)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">Personalized Learning Roadmap</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Generate a tailored, step-by-step learning plan adapted to your target career, current skills, and weekly schedule.
        </p>
      </div>

      <DemoBanner message={notice} />

      {/* Generator Card */}
      <form onSubmit={handleGenerate} className="card p-5 grid gap-4 md:grid-cols-4 items-end">
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Career Goal</label>
          <select
            className="input-field"
            value={form.career_goal}
            onChange={(e) => setForm({ ...form, career_goal: e.target.value })}
          >
            {CAREER_LIST.map((c) => (
              <option key={c}>{c}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Knowledge Level</label>
          <select
            className="input-field"
            value={form.knowledge_level}
            onChange={(e) => setForm({ ...form, knowledge_level: e.target.value })}
          >
            <option>Beginner</option>
            <option>Intermediate</option>
            <option>Advanced</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Hours / Week</label>
          <input
            type="number"
            min="1"
            max="80"
            className="input-field"
            value={form.available_hours_per_week}
            onChange={(e) => setForm({ ...form, available_hours_per_week: e.target.value })}
          />
        </div>
        <button type="submit" disabled={generating} className="btn-primary h-[42px]">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {generating ? 'Building...' : 'Generate Roadmap'}
        </button>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/50 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex h-60 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : !activeRoadmap ? (
        <div className="card p-12 text-center space-y-3">
          <Map className="h-10 w-10 text-brand-500 mx-auto" />
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">No roadmap created yet</h3>
          <p className="text-sm text-slate-500 max-w-md mx-auto">
            Pick your target career above and click <strong>Generate Roadmap</strong> to build your personalized milestones.
          </p>
        </div>
      ) : (
        <div className="space-y-5">
          {/* Saved roadmaps tabs */}
          {roadmaps.length > 1 && (
            <div className="flex flex-wrap gap-2">
              {roadmaps.map((rm) => (
                <button
                  key={rm.id}
                  onClick={() => {
                    setActiveId(rm.id)
                    setExpandedTopic(rm.topics?.[0]?.id || null)
                  }}
                  className={`rounded-xl px-3.5 py-2 text-xs font-semibold border transition ${
                    rm.id === activeRoadmap.id
                      ? 'bg-brand-600 text-white border-brand-600'
                      : 'bg-white text-slate-600 border-slate-200 hover:border-brand-300 dark:bg-slate-900 dark:border-slate-700 dark:text-slate-300'
                  }`}
                >
                  {rm.career_goal} ({rm.completion_percentage}%)
                </button>
              ))}
            </div>
          )}

          {/* Active Roadmap Header */}
          <div className="card p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
              <div>
                <div className="flex items-center gap-2 flex-wrap">
                  <h2 className="font-display text-xl font-bold text-slate-900 dark:text-white">
                    {activeRoadmap.title}
                  </h2>
                  <span className="badge bg-brand-100 text-brand-700 dark:bg-brand-950/60 dark:text-brand-300">
                    {activeRoadmap.knowledge_level}
                  </span>
                  <span className="badge bg-accent-100 text-accent-700 dark:bg-accent-950/60 dark:text-accent-300">
                    ~{activeRoadmap.estimated_weeks} weeks
                  </span>
                </div>
                <p className="mt-1.5 text-sm text-slate-600 dark:text-slate-400">{activeRoadmap.summary}</p>
              </div>
              <button
                onClick={() => handleDelete(activeRoadmap.id)}
                className="btn-secondary text-rose-600 hover:bg-rose-50 dark:text-rose-400 self-start"
                title="Delete roadmap"
              >
                <Trash2 className="h-4 w-4" />
              </button>
            </div>

            <div>
              <div className="flex justify-between text-xs font-semibold mb-1.5">
                <span className="text-slate-600 dark:text-slate-400">
                  Progress: {activeRoadmap.completed_topics} / {activeRoadmap.total_topics} topics completed
                </span>
                <span className="text-brand-600 dark:text-brand-400">{activeRoadmap.completion_percentage}%</span>
              </div>
              <div className="h-2.5 w-full rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-brand-600 to-accent-600 transition-all duration-300"
                  style={{ width: `${activeRoadmap.completion_percentage}%` }}
                />
              </div>
            </div>
          </div>

          {/* Topics Accordion */}
          <div className="space-y-3">
            {activeRoadmap.topics.map((topic) => {
              const isOpen = expandedTopic === topic.id
              return (
                <div
                  key={topic.id}
                  className={`card overflow-hidden ${topic.is_completed ? 'border-emerald-200/80 dark:border-emerald-900/60' : ''}`}
                >
                  <div className="flex items-center gap-3 p-4 sm:p-5">
                    <button
                      onClick={() => handleToggleTopic(activeRoadmap.id, topic)}
                      className="shrink-0 transition hover:scale-110"
                      aria-label={topic.is_completed ? 'Mark topic pending' : 'Mark topic completed'}
                    >
                      {topic.is_completed ? (
                        <CheckCircle2 className="h-6 w-6 text-emerald-500" />
                      ) : (
                        <Circle className="h-6 w-6 text-slate-300 hover:text-brand-500 dark:text-slate-600" />
                      )}
                    </button>

                    <button
                      onClick={() => setExpandedTopic(isOpen ? null : topic.id)}
                      className="flex-1 text-left flex items-center justify-between gap-3 min-w-0"
                    >
                      <div className="min-w-0">
                        <p className={`font-semibold text-sm sm:text-base ${topic.is_completed ? 'line-through text-slate-400' : 'text-slate-900 dark:text-white'}`}>
                          {topic.order_index}. {topic.title}
                        </p>
                        <div className="flex items-center gap-3 mt-1 text-xs text-slate-500">
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3 w-3" /> {topic.estimated_duration}
                          </span>
                          <span className="badge bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                            {topic.difficulty}
                          </span>
                        </div>
                      </div>
                      {isOpen ? (
                        <ChevronUp className="h-4 w-4 text-slate-400 shrink-0" />
                      ) : (
                        <ChevronDown className="h-4 w-4 text-slate-400 shrink-0" />
                      )}
                    </button>
                  </div>

                  {isOpen && (
                    <div className="border-t border-slate-100 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-900/60 px-5 py-4 space-y-4 text-sm">
                      <p className="text-slate-600 dark:text-slate-300">{topic.description}</p>

                      <div className="grid gap-4 md:grid-cols-2">
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1.5">Learning Objectives</p>
                          <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700 dark:text-slate-300">
                            {topic.objectives.map((o) => <li key={o}>{o}</li>)}
                          </ul>
                        </div>
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1.5">Practice Exercises</p>
                          <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700 dark:text-slate-300">
                            {topic.exercises.map((ex) => <li key={ex}>{ex}</li>)}
                          </ul>
                        </div>
                      </div>

                      <div className="grid gap-4 md:grid-cols-2">
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1.5">Mini Project</p>
                          <ul className="list-disc pl-4 space-y-1 text-xs text-slate-700 dark:text-slate-300">
                            {topic.mini_projects.map((mp) => <li key={mp}>{mp}</li>)}
                          </ul>
                        </div>
                        <div>
                          <p className="text-xs font-bold uppercase tracking-wide text-slate-500 mb-1.5">Recommended Resources</p>
                          <div className="space-y-1">
                            {topic.resources.map((res, idx) => (
                              <a
                                key={idx}
                                href={res.url}
                                target="_blank"
                                rel="noreferrer"
                                className="inline-flex items-center gap-1.5 text-xs font-medium text-brand-600 hover:underline dark:text-brand-400"
                              >
                                {res.title} <ExternalLink className="h-3 w-3" />
                              </a>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
