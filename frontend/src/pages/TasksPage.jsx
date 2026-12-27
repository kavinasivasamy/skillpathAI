import { useEffect, useState } from 'react'
import { CheckCircle2, Circle, Flame, Loader2, Plus, Sparkles, Target, Trash2 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

export function TasksPage() {
  const [data, setData] = useState(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [newTask, setNewTask] = useState({ title: '', category: 'Learning', estimated_minutes: 30 })

  const load = async () => {
    try {
      const res = await apiRequest('/tasks')
      setData(res)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleGenerate = async () => {
    setGenerating(true)
    setError('')
    try {
      const res = await apiRequest('/tasks/generate', {
        method: 'POST',
        body: JSON.stringify({ count: 4 }),
      })
      setNotice(res.notice || '')
      await load()
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  const handleAdd = async (e) => {
    e.preventDefault()
    if (!newTask.title.trim()) return
    try {
      await apiRequest('/tasks', {
        method: 'POST',
        body: JSON.stringify({ ...newTask, estimated_minutes: Number(newTask.estimated_minutes) }),
      })
      setNewTask({ title: '', category: 'Learning', estimated_minutes: 30 })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleToggle = async (task) => {
    try {
      await apiRequest(`/tasks/${task.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ is_completed: !task.is_completed }),
      })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/tasks/${id}`, { method: 'DELETE' })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  if (loading || !data) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">Daily Learning Tasks</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Stay consistent with bite-sized goals, daily streaks, and weekly progress tracking.
          </p>
        </div>
        <button onClick={handleGenerate} disabled={generating} className="btn-primary shrink-0">
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
          {generating ? 'Generating...' : 'Generate AI Daily Tasks'}
        </button>
      </div>

      <DemoBanner message={notice} />
      {error && <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>}

      {/* Metric Strip */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card p-5 flex items-center gap-4">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-amber-500 to-orange-500 text-white">
            <Flame className="h-6 w-6" />
          </div>
          <div>
            <p className="text-xs text-slate-500">Current Streak</p>
            <p className="font-display text-2xl font-bold">{data.streak_days} day(s)</p>
          </div>
        </div>
        <div className="card p-5">
          <div className="flex justify-between text-xs font-semibold mb-2">
            <span className="text-slate-500">Today&apos;s Progress</span>
            <span className="text-brand-600">{data.today_completed}/{data.today_total}</span>
          </div>
          <div className="h-2.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-brand-600 to-accent-600" style={{ width: `${data.today_percentage}%` }} />
          </div>
          <p className="text-xs text-slate-400 mt-1.5">{data.today_percentage}% complete</p>
        </div>
        <div className="card p-5">
          <div className="flex justify-between text-xs font-semibold mb-2">
            <span className="text-slate-500 flex items-center gap-1"><Target className="h-3.5 w-3.5" /> Weekly Goal</span>
            <span className="text-accent-600">{data.week_completed}/{data.weekly_goal}</span>
          </div>
          <div className="h-2.5 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
            <div className="h-full bg-gradient-to-r from-accent-600 to-fuchsia-500" style={{ width: `${data.weekly_goal_percentage}%` }} />
          </div>
          <p className="text-xs text-slate-400 mt-1.5">{data.weekly_goal_percentage}% of weekly target</p>
        </div>
      </div>

      {/* Add Manual Task */}
      <form onSubmit={handleAdd} className="card p-4 grid gap-3 sm:grid-cols-12 items-center">
        <input
          type="text"
          className="input-field sm:col-span-6"
          placeholder="Add a custom study task for today..."
          value={newTask.title}
          onChange={(e) => setNewTask({ ...newTask, title: e.target.value })}
        />
        <select
          className="input-field sm:col-span-2"
          value={newTask.category}
          onChange={(e) => setNewTask({ ...newTask, category: e.target.value })}
        >
          <option>Learning</option>
          <option>Practice</option>
          <option>Project</option>
          <option>Interview</option>
          <option>Resume</option>
        </select>
        <input
          type="number"
          min="5"
          max="240"
          className="input-field sm:col-span-2"
          placeholder="Mins"
          value={newTask.estimated_minutes}
          onChange={(e) => setNewTask({ ...newTask, estimated_minutes: e.target.value })}
        />
        <button type="submit" className="btn-secondary sm:col-span-2 h-[42px]">
          <Plus className="h-4 w-4" /> Add
        </button>
      </form>

      <div className="grid gap-6 lg:grid-cols-5">
        {/* Today's Checklist */}
        <div className="card p-6 lg:col-span-3 space-y-3">
          <h2 className="font-bold text-slate-900 dark:text-white">Today&apos;s Tasks ({data.today})</h2>
          {data.today_tasks.length === 0 ? (
            <p className="text-sm text-slate-400 py-8 text-center">
              No tasks for today yet. Add one above or click <strong>Generate AI Daily Tasks</strong>!
            </p>
          ) : (
            <div className="space-y-2.5">
              {data.today_tasks.map((t) => (
                <div
                  key={t.id}
                  className="flex items-start gap-3 rounded-xl border border-slate-200/80 p-3.5 dark:border-slate-800"
                >
                  <button onClick={() => handleToggle(t)} className="shrink-0 mt-0.5">
                    {t.is_completed ? (
                      <CheckCircle2 className="h-5 w-5 text-emerald-500" />
                    ) : (
                      <Circle className="h-5 w-5 text-slate-300 hover:text-brand-500" />
                    )}
                  </button>
                  <div className="flex-1 min-w-0">
                    <p className={`text-sm font-semibold ${t.is_completed ? 'line-through text-slate-400' : 'text-slate-900 dark:text-white'}`}>
                      {t.title}
                    </p>
                    {t.description && <p className="text-xs text-slate-500 mt-0.5">{t.description}</p>}
                    <div className="flex items-center gap-2 mt-1.5">
                      <span className="badge bg-brand-50 text-brand-700 dark:bg-brand-950/60 dark:text-brand-300">{t.category}</span>
                      <span className="text-[11px] text-slate-400">{t.estimated_minutes} min</span>
                    </div>
                  </div>
                  <button onClick={() => handleDelete(t.id)} className="p-1 text-slate-400 hover:text-rose-500">
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* 7-Day History Chart */}
        <div className="card p-6 lg:col-span-2">
          <h2 className="font-bold text-slate-900 dark:text-white mb-1">7-Day Completion History</h2>
          <p className="text-xs text-slate-500 mb-5">Completed tasks per day</p>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.history} margin={{ top: 5, right: 5, left: -25, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" opacity={0.4} />
                <XAxis dataKey="label" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip />
                <Bar dataKey="completed" name="Completed" fill="#2563eb" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}
