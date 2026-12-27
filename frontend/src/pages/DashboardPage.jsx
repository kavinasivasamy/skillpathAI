import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  Award,
  CheckCircle2,
  Clock,
  Flame,
  Loader2,
  Map,
  Sparkles,
  Target,
  TrendingUp,
} from 'lucide-react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { apiRequest } from '../api/client'

export function DashboardPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    apiRequest('/dashboard')
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex h-72 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="card p-6 text-center text-rose-600 dark:text-rose-400">
        {error || 'Could not load dashboard analytics.'}
      </div>
    )
  }

  const statCards = [
    {
      label: 'Career Readiness',
      value: `${data.career_readiness}%`,
      sub: data.career_goal,
      icon: Target,
      accent: 'from-brand-600 to-accent-600',
    },
    {
      label: 'Roadmap Completion',
      value: `${data.roadmap_completion_pct}%`,
      sub: `${data.completed_topics} of ${data.total_topics} topics done`,
      icon: Map,
      accent: 'from-blue-500 to-cyan-500',
    },
    {
      label: 'Total Skills Logged',
      value: data.total_skills,
      sub: `${data.skill_coverage_pct}% target coverage`,
      icon: Award,
      accent: 'from-accent-600 to-fuchsia-500',
    },
    {
      label: 'Learning Streak',
      value: `${data.streak_days}d`,
      sub: `${data.pending_topics} pending topic(s)`,
      icon: Flame,
      accent: 'from-amber-500 to-orange-500',
    },
  ]

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-brand-600 via-indigo-600 to-accent-600 p-6 sm:p-8 text-white shadow-glow">
        <div className="relative z-10 flex flex-col md:flex-row md:items-center md:justify-between gap-5">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-blue-100/90 flex items-center gap-1.5">
              <Sparkles className="h-3.5 w-3.5" /> Personalized Student Workspace
            </p>
            <h1 className="mt-2 font-display text-2xl sm:text-3xl font-bold">
              Welcome back, {data.welcome_name.split(' ')[0]}!
            </h1>
            <p className="mt-2 text-sm text-blue-100 max-w-xl">
              Target career: <strong className="text-white">{data.career_goal}</strong>. Keep building
              momentum with your next recommended milestone below.
            </p>
          </div>
          <Link
            to={data.next_task.link}
            className="inline-flex items-center gap-2 self-start md:self-center rounded-xl bg-white px-5 py-3 text-sm font-semibold text-brand-700 shadow-sm transition hover:bg-blue-50"
          >
            Next: {data.next_task.title.slice(0, 28)}
            {data.next_task.title.length > 28 ? '…' : ''}
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {statCards.map(({ label, value, sub, icon: Icon, accent }) => (
          <div key={label} className="card p-5">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-slate-500 dark:text-slate-400">{label}</p>
                <p className="mt-2 font-display text-3xl font-bold text-slate-900 dark:text-white">{value}</p>
                <p className="mt-1 text-xs text-slate-500 dark:text-slate-400 truncate max-w-[180px]">{sub}</p>
              </div>
              <div className={`flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br ${accent} text-white shadow-sm`}>
                <Icon className="h-5 w-5" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-6 lg:col-span-2">
          <div className="flex items-center justify-between mb-5">
            <div>
              <h2 className="font-bold text-slate-900 dark:text-white">Weekly Learning Progress</h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">Daily tasks & roadmap topics completed over the last 7 days</p>
            </div>
            <TrendingUp className="h-5 w-5 text-brand-500" />
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.weekly_progress} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="progressFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#4f46e5" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#4f46e5" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" opacity={0.4} />
                <XAxis dataKey="day" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    borderRadius: '12px',
                    border: '1px solid #e2e8f0',
                    backgroundColor: '#fff',
                    color: '#0f172a',
                    fontSize: '12px',
                  }}
                />
                <Area type="monotone" dataKey="tasks_completed" name="Tasks Done" stroke="#2563eb" strokeWidth={2.5} fill="url(#progressFill)" />
                <Area type="monotone" dataKey="topics_completed" name="Topics Done" stroke="#7c3aed" strokeWidth={2} fillOpacity={0} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <h2 className="font-bold text-slate-900 dark:text-white mb-1">Skill Proficiency</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mb-5">Breakdown of your tracked skills</p>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.skill_distribution} margin={{ top: 5, right: 5, left: -25, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" opacity={0.4} />
                <XAxis dataKey="level" tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    borderRadius: '12px',
                    border: '1px solid #e2e8f0',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="count" name="Skills" fill="#7c3aed" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Bottom Row: Readiness Summary + Recommendations + Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-6 space-y-4">
          <h2 className="font-bold text-slate-900 dark:text-white">Recommended Next Actions</h2>
          <div className="space-y-3">
            {data.recommendations.map((tip) => (
              <Link
                key={tip.title}
                to={tip.action}
                className="flex items-start justify-between gap-3 rounded-xl border border-slate-200/80 p-3.5 transition hover:border-brand-300 hover:bg-brand-50/40 dark:border-slate-800 dark:hover:border-brand-800 dark:hover:bg-slate-800/60"
              >
                <div>
                  <p className="text-sm font-semibold text-slate-900 dark:text-white">{tip.title}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{tip.description}</p>
                </div>
                <ArrowRight className="h-4 w-4 shrink-0 text-brand-600 mt-1" />
              </Link>
            ))}
          </div>

          <div className="grid grid-cols-3 gap-3 pt-2 border-t border-slate-100 dark:border-slate-800 text-center">
            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="text-lg font-bold text-brand-600 dark:text-brand-400">
                {data.latest_resume_score !== null ? `${data.latest_resume_score}` : '—'}
              </p>
              <p className="text-[11px] text-slate-500">Resume Score</p>
            </div>
            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="text-lg font-bold text-accent-600 dark:text-accent-400">
                {data.interviews_taken > 0 ? `${data.avg_interview_score}` : '—'}
              </p>
              <p className="text-[11px] text-slate-500">Interview Avg</p>
            </div>
            <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
              <p className="text-lg font-bold text-emerald-600 dark:text-emerald-400">{data.projects_completed}</p>
              <p className="text-[11px] text-slate-500">Projects Done</p>
            </div>
          </div>
        </div>

        <div className="card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-bold text-slate-900 dark:text-white">Recent Activity</h2>
            <Clock className="h-4 w-4 text-slate-400" />
          </div>
          {data.recent_activities.length === 0 ? (
            <p className="text-sm text-slate-500 dark:text-slate-400 py-8 text-center">
              No activity recorded yet. Start by updating your profile or generating a roadmap!
            </p>
          ) : (
            <ul className="space-y-3">
              {data.recent_activities.map((act) => (
                <li key={act.id} className="flex items-start gap-3 text-sm">
                  <CheckCircle2 className="h-4 w-4 text-brand-500 shrink-0 mt-0.5" />
                  <div className="min-w-0 flex-1">
                    <p className="text-slate-700 dark:text-slate-200">{act.description}</p>
                    <p className="text-[11px] text-slate-400">
                      {act.created_at ? new Date(act.created_at).toLocaleString() : ''}
                    </p>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  )
}
