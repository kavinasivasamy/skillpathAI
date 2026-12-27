import { useEffect, useState } from 'react'
import { CheckCircle2, Loader2, Mic, Send, Sparkles } from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

export function InterviewsPage() {
  const [sessions, setSessions] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [drafts, setDrafts] = useState({})
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState(false)
  const [submittingId, setSubmittingId] = useState(null)

  const [config, setConfig] = useState({
    career_role: 'Full Stack Developer',
    category: 'Technical',
    difficulty: 'Intermediate',
    question_count: 4,
  })

  useEffect(() => {
    Promise.all([apiRequest('/interviews'), apiRequest('/profile')])
      .then(([iData, prof]) => {
        const list = iData.interviews || []
        setSessions(list)
        if (list.length > 0) setActiveId(list[0].id)
        if (prof.preferred_career) setConfig((prev) => ({ ...prev, career_role: prof.preferred_career }))
        if (list.some((iv) => iv.is_demo_mode)) {
          setNotice('Showing Demo Mode mock interview evaluation. Add GEMINI_API_KEY in backend/.env for live Gemini feedback.')
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  const active = sessions.find((s) => s.id === activeId) || sessions[0]

  const handleStart = async (e) => {
    e.preventDefault()
    setStarting(true)
    setError('')
    try {
      const iv = await apiRequest('/interviews/start', {
        method: 'POST',
        body: JSON.stringify({ ...config, question_count: Number(config.question_count) }),
      })
      setSessions((prev) => [iv, ...prev])
      setActiveId(iv.id)
      setNotice(iv.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setStarting(false)
    }
  }

  const handleSubmitAnswer = async (ansId) => {
    const answer = (drafts[ansId] || '').trim()
    if (answer.length < 5) {
      setError('Please write a slightly longer answer before submitting.')
      return
    }
    setSubmittingId(ansId)
    setError('')
    try {
      const updated = await apiRequest(`/interviews/${active.id}/answers/${ansId}`, {
        method: 'POST',
        body: JSON.stringify({ answer }),
      })
      setSessions((prev) => prev.map((s) => (s.id === updated.id ? updated : s)))
      setNotice(updated.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmittingId(null)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">AI Mock Interview</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Practice Technical, HR, Programming, and Aptitude questions with structured feedback and sample answers.
        </p>
      </div>

      <DemoBanner message={notice} />

      <form onSubmit={handleStart} className="card p-5 grid gap-4 md:grid-cols-5 items-end">
        <div className="md:col-span-2">
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Target Role</label>
          <input
            type="text"
            className="input-field"
            value={config.career_role}
            onChange={(e) => setConfig({ ...config, career_role: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Category</label>
          <select
            className="input-field"
            value={config.category}
            onChange={(e) => setConfig({ ...config, category: e.target.value })}
          >
            <option>Technical</option>
            <option>HR</option>
            <option>Programming</option>
            <option>Aptitude</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 dark:text-slate-300 mb-1.5">Difficulty</label>
          <select
            className="input-field"
            value={config.difficulty}
            onChange={(e) => setConfig({ ...config, difficulty: e.target.value })}
          >
            <option>Beginner</option>
            <option>Intermediate</option>
            <option>Advanced</option>
          </select>
        </div>
        <button type="submit" disabled={starting} className="btn-primary h-[42px]">
          {starting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          Start Session
        </button>
      </form>

      {error && <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>}

      {loading ? (
        <div className="flex h-60 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : sessions.length === 0 ? (
        <div className="card p-12 text-center space-y-3">
          <Mic className="h-10 w-10 text-brand-500 mx-auto" />
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">No interview sessions yet</h3>
          <p className="text-sm text-slate-500">Pick a category above and click <strong>Start Session</strong> to practice.</p>
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* History sidebar */}
          <div className="lg:col-span-4 space-y-2.5">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 px-1">Interview History</h2>
            {sessions.map((iv) => (
              <button
                key={iv.id}
                onClick={() => setActiveId(iv.id)}
                className={`card w-full p-4 text-left ${
                  active?.id === iv.id ? 'ring-2 ring-brand-500 border-brand-400' : 'hover:border-brand-200'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-bold text-sm text-slate-900 dark:text-white">{iv.category}</span>
                  <span
                    className={`badge ${
                      iv.status === 'completed'
                        ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300'
                        : 'bg-blue-100 text-blue-700 dark:bg-blue-950/50 dark:text-blue-300'
                    }`}
                  >
                    {iv.status}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-1">{iv.career_role} • {iv.difficulty}</p>
                <p className="text-xs font-semibold text-brand-600 dark:text-brand-400 mt-1.5">
                  Avg Score: {iv.average_score}/100 ({iv.answered_count}/{iv.question_count} answered)
                </p>
              </button>
            ))}
          </div>

          {/* Active questions */}
          {active && (
            <div className="lg:col-span-8 space-y-4">
              {active.answers.map((ans) => (
                <div key={ans.id} className="card p-6 space-y-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <span className="text-xs font-bold uppercase tracking-wide text-brand-600 dark:text-brand-400">
                        Question {ans.order_index} • {ans.question_type}
                      </span>
                      <p className="mt-1.5 font-semibold text-slate-900 dark:text-white">{ans.question}</p>
                    </div>
                    {ans.score !== null && (
                      <span className="shrink-0 rounded-xl bg-gradient-to-br from-brand-600 to-accent-600 px-3 py-1.5 text-sm font-bold text-white">
                        {ans.score}/100
                      </span>
                    )}
                  </div>

                  {ans.user_answer ? (
                    <div className="space-y-3 text-xs">
                      <div className="rounded-xl bg-slate-50 p-3.5 dark:bg-slate-800/60">
                        <p className="font-bold text-slate-600 dark:text-slate-300 mb-1 flex items-center gap-1">
                          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" /> Your Submitted Answer
                        </p>
                        <p className="text-slate-700 dark:text-slate-200 whitespace-pre-wrap">{ans.user_answer}</p>
                      </div>

                      <div className="rounded-xl bg-brand-50/70 p-3.5 dark:bg-brand-950/30">
                        <p className="font-bold text-brand-700 dark:text-brand-300 mb-1">Evaluation Feedback</p>
                        <p className="text-slate-700 dark:text-slate-200">{ans.feedback}</p>
                      </div>

                      <div className="grid gap-3 sm:grid-cols-2">
                        <div className="rounded-xl border border-emerald-200/80 p-3 dark:border-emerald-900/50">
                          <p className="font-bold text-emerald-700 dark:text-emerald-400 mb-1">Strengths</p>
                          <ul className="list-disc pl-4 space-y-0.5 text-slate-600 dark:text-slate-300">
                            {ans.strengths.map((s, i) => <li key={i}>{s}</li>)}
                          </ul>
                        </div>
                        <div className="rounded-xl border border-amber-200/80 p-3 dark:border-amber-900/50">
                          <p className="font-bold text-amber-700 dark:text-amber-400 mb-1">Weaknesses</p>
                          <ul className="list-disc pl-4 space-y-0.5 text-slate-600 dark:text-slate-300">
                            {ans.weaknesses.map((w, i) => <li key={i}>{w}</li>)}
                          </ul>
                        </div>
                      </div>

                      <div>
                        <p className="font-bold text-slate-700 dark:text-slate-200 mb-1">How to Improve</p>
                        <ul className="list-disc pl-4 space-y-0.5 text-slate-600 dark:text-slate-400">
                          {ans.improvements.map((im, i) => <li key={i}>{im}</li>)}
                        </ul>
                      </div>

                      <div className="rounded-xl border border-accent-200 bg-accent-50/50 p-3.5 dark:border-accent-900/50 dark:bg-accent-950/30">
                        <p className="font-bold text-accent-700 dark:text-accent-300 mb-1">Strong Sample Answer</p>
                        <p className="text-slate-700 dark:text-slate-200 leading-relaxed">{ans.sample_answer}</p>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      <textarea
                        rows={4}
                        className="input-field"
                        placeholder="Type your answer clearly as you would explain it to an interviewer..."
                        value={drafts[ans.id] || ''}
                        onChange={(e) => setDrafts((prev) => ({ ...prev, [ans.id]: e.target.value }))}
                      />
                      <button
                        onClick={() => handleSubmitAnswer(ans.id)}
                        disabled={submittingId === ans.id}
                        className="btn-primary"
                      >
                        {submittingId === ans.id ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                        {submittingId === ans.id ? 'Evaluating...' : 'Submit Answer for Feedback'}
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
