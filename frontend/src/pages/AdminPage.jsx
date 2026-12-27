import { useEffect, useState } from 'react'
import { Activity, Loader2, Shield, Users } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiRequest } from '../api/client'

export function AdminPage() {
  const [stats, setStats] = useState(null)
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    try {
      const [s, u] = await Promise.all([apiRequest('/admin/stats'), apiRequest('/admin/users')])
      setStats(s)
      setUsers(u.users || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const toggleActive = async (user) => {
    setError('')
    try {
      await apiRequest(`/admin/users/${user.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ is_active: !user.is_active }),
      })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  const toggleRole = async (user) => {
    setError('')
    try {
      await apiRequest(`/admin/users/${user.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ role: user.role === 'admin' ? 'student' : 'admin' }),
      })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  if (loading || !stats) {
    return (
      <div className="flex h-64 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Shield className="h-6 w-6 text-brand-600" /> Admin Panel
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Platform usage analytics, student counts, and role-based user management.
        </p>
      </div>

      {error && <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</div>}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { label: 'Total Students', value: stats.total_students },
          { label: 'Active Accounts', value: stats.active_accounts },
          { label: 'Active (Last 7 Days)', value: stats.active_last_7_days },
          { label: 'Total Roadmaps', value: stats.total_roadmaps },
        ].map((k) => (
          <div key={k.label} className="card p-5">
            <p className="text-xs font-medium text-slate-500">{k.label}</p>
            <p className="mt-2 font-display text-3xl font-bold text-slate-900 dark:text-white">{k.value}</p>
          </div>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-6">
          <h2 className="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <Activity className="h-4 w-4 text-brand-500" /> Feature Usage Analytics
          </h2>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.usage_chart} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" opacity={0.4} />
                <XAxis dataKey="feature" stroke="#94a3b8" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} stroke="#94a3b8" tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="count" name="Total" fill="#4f46e5" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-6">
          <h2 className="font-bold text-slate-900 dark:text-white mb-4">Popular Target Careers</h2>
          {stats.popular_careers.length === 0 ? (
            <p className="text-sm text-slate-400 py-8 text-center">No student career goals set yet.</p>
          ) : (
            <div className="space-y-3">
              {stats.popular_careers.map((c) => (
                <div key={c.career} className="flex items-center justify-between text-sm">
                  <span className="font-medium text-slate-700 dark:text-slate-200">{c.career}</span>
                  <span className="badge bg-brand-100 text-brand-700 dark:bg-brand-950/60 dark:text-brand-300">
                    {c.students} student(s)
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* User Management Table */}
      <div className="card overflow-hidden">
        <div className="p-5 border-b border-slate-200/80 dark:border-slate-800 flex items-center gap-2">
          <Users className="h-5 w-5 text-brand-600" />
          <h2 className="font-bold text-slate-900 dark:text-white">Registered Users ({users.length})</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 dark:bg-slate-800/70 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3">Name</th>
                <th className="px-5 py-3">Email</th>
                <th className="px-5 py-3">Career Goal</th>
                <th className="px-5 py-3">Role</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  <td className="px-5 py-3.5 font-semibold text-slate-900 dark:text-white">{u.full_name}</td>
                  <td className="px-5 py-3.5 text-slate-600 dark:text-slate-300">{u.email}</td>
                  <td className="px-5 py-3.5 text-slate-500">{u.preferred_career || '—'}</td>
                  <td className="px-5 py-3.5">
                    <span className={`badge ${u.role === 'admin' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'}`}>
                      {u.role}
                    </span>
                  </td>
                  <td className="px-5 py-3.5">
                    <span className={`badge ${u.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'}`}>
                      {u.is_active ? 'Active' : 'Disabled'}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-right space-x-2 whitespace-nowrap">
                    <button onClick={() => toggleRole(u)} className="btn-secondary py-1 px-2.5 text-xs">
                      Make {u.role === 'admin' ? 'Student' : 'Admin'}
                    </button>
                    <button onClick={() => toggleActive(u)} className="btn-secondary py-1 px-2.5 text-xs">
                      {u.is_active ? 'Disable' : 'Enable'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
