import { useEffect, useState } from 'react'
import { CheckCircle2, Loader2, Plus, Save, Trash2, X } from 'lucide-react'
import { apiRequest } from '../api/client'
import { useAuth } from '../context/AuthContext'

function TagInput({ label, values, onChange, placeholder }) {
  const [input, setInput] = useState('')

  const add = () => {
    const clean = input.trim()
    if (!clean) return
    if (!values.some((v) => v.toLowerCase() === clean.toLowerCase())) {
      onChange([...values, clean])
    }
    setInput('')
  }

  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">{label}</label>
      <div className="flex gap-2">
        <input
          type="text"
          className="input-field"
          placeholder={placeholder}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              e.preventDefault()
              add()
            }
          }}
        />
        <button type="button" onClick={add} className="btn-secondary px-3.5 shrink-0">
          <Plus className="h-4 w-4" />
        </button>
      </div>
      <div className="mt-2.5 flex flex-wrap gap-2">
        {values.map((tag) => (
          <span
            key={tag}
            className="badge bg-brand-50 text-brand-700 border border-brand-200 dark:bg-brand-950/60 dark:text-brand-300 dark:border-brand-800"
          >
            {tag}
            <button
              type="button"
              onClick={() => onChange(values.filter((v) => v !== tag))}
              className="ml-1 hover:text-rose-500"
            >
              <X className="h-3 w-3" />
            </button>
          </span>
        ))}
        {values.length === 0 && <span className="text-xs text-slate-400">None added yet</span>}
      </div>
    </div>
  )
}

export function ProfilePage() {
  const { setUser } = useAuth()
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [careerOptions, setCareerOptions] = useState([])
  const [skills, setSkills] = useState([])
  const [completion, setCompletion] = useState(0)

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    college_name: '',
    department: '',
    academic_year: '1st Year',
    technical_skills: [],
    programming_languages: [],
    interests: [],
    preferred_career: '',
    knowledge_level: 'Beginner',
    career_goals: '',
    daily_hours: 2,
    weekly_goal_tasks: 10,
  })

  const [newSkill, setNewSkill] = useState({ name: '', category: 'Technical', proficiency: 'Beginner' })

  const load = async () => {
    try {
      const data = await apiRequest('/profile')
      setForm({
        full_name: data.user.full_name || '',
        email: data.user.email || '',
        college_name: data.college_name || '',
        department: data.department || '',
        academic_year: data.academic_year || '1st Year',
        technical_skills: data.technical_skills || [],
        programming_languages: data.programming_languages || [],
        interests: data.interests || [],
        preferred_career: data.preferred_career || '',
        knowledge_level: data.knowledge_level || 'Beginner',
        career_goals: data.career_goals || '',
        daily_hours: data.daily_hours ?? 2,
        weekly_goal_tasks: data.weekly_goal_tasks ?? 10,
      })
      setCareerOptions(data.career_options || [])
      setSkills(data.skills || [])
      setCompletion(data.completion_percentage || 0)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setMessage('')
    setError('')
    try {
      const updated = await apiRequest('/profile', {
        method: 'PUT',
        body: JSON.stringify({
          full_name: form.full_name,
          college_name: form.college_name,
          department: form.department,
          academic_year: form.academic_year,
          technical_skills: form.technical_skills,
          programming_languages: form.programming_languages,
          interests: form.interests,
          preferred_career: form.preferred_career,
          knowledge_level: form.knowledge_level,
          career_goals: form.career_goals,
          daily_hours: Number(form.daily_hours),
          weekly_goal_tasks: Number(form.weekly_goal_tasks),
        }),
      })
      setSkills(updated.skills || [])
      setCompletion(updated.completion_percentage || 0)
      setUser((prev) => (prev ? { ...prev, full_name: updated.user.full_name } : prev))
      setMessage('Profile saved successfully! Your recommendations and roadmaps will use these details.')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleAddSkill = async (e) => {
    e.preventDefault()
    if (!newSkill.name.trim()) return
    try {
      await apiRequest('/profile/skills', {
        method: 'POST',
        body: JSON.stringify(newSkill),
      })
      setNewSkill({ name: '', category: 'Technical', proficiency: 'Beginner' })
      await load()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleSkillProficiency = async (skillId, proficiency) => {
    try {
      await apiRequest(`/profile/skills/${skillId}`, {
        method: 'PUT',
        body: JSON.stringify({ proficiency }),
      })
      setSkills((prev) => prev.map((s) => (s.id === skillId ? { ...s, proficiency } : s)))
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDeleteSkill = async (skillId) => {
    try {
      await apiRequest(`/profile/skills/${skillId}`, { method: 'DELETE' })
      setSkills((prev) => prev.filter((s) => s.id !== skillId))
    } catch (err) {
      setError(err.message)
    }
  }

  if (loading) {
    return (
      <div className="flex h-72 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">Student Profile</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Keep your academic background, skills, and goals up to date for accurate AI personalization.
          </p>
        </div>
        <div className="card px-4 py-2.5 flex items-center gap-3">
          <div className="text-xs font-semibold text-slate-500 dark:text-slate-400">Profile Complete</div>
          <div className="w-24 h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-600 to-accent-600 transition-all"
              style={{ width: `${completion}%` }}
            />
          </div>
          <span className="text-sm font-bold text-brand-600 dark:text-brand-400">{completion}%</span>
        </div>
      </div>

      {message && (
        <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800 dark:border-emerald-900/60 dark:bg-emerald-950/50 dark:text-emerald-300">
          <CheckCircle2 className="h-4 w-4 shrink-0" /> {message}
        </div>
      )}
      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/50 dark:text-rose-300">
          {error}
        </div>
      )}

      <form onSubmit={handleSave} className="card p-6 space-y-6">
        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Full Name</label>
            <input
              type="text"
              required
              className="input-field"
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Email Address</label>
            <input type="email" disabled className="input-field opacity-70 cursor-not-allowed" value={form.email} />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">College Name</label>
            <input
              type="text"
              className="input-field"
              placeholder="e.g. PSG College of Technology"
              value={form.college_name}
              onChange={(e) => setForm({ ...form, college_name: e.target.value })}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Department</label>
            <input
              type="text"
              className="input-field"
              placeholder="e.g. Computer Science & Engineering"
              value={form.department}
              onChange={(e) => setForm({ ...form, department: e.target.value })}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Current Academic Year</label>
            <select
              className="input-field"
              value={form.academic_year}
              onChange={(e) => setForm({ ...form, academic_year: e.target.value })}
            >
              <option>1st Year</option>
              <option>2nd Year</option>
              <option>3rd Year</option>
              <option>4th Year / Final Year</option>
              <option>Postgraduate</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Preferred Career</label>
            <select
              className="input-field"
              value={form.preferred_career}
              onChange={(e) => setForm({ ...form, preferred_career: e.target.value })}
            >
              <option value="">-- Open / Still Exploring --</option>
              {careerOptions.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Current Knowledge Level</label>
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
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Study Hrs/Day</label>
              <input
                type="number"
                min="0.5"
                max="16"
                step="0.5"
                className="input-field"
                value={form.daily_hours}
                onChange={(e) => setForm({ ...form, daily_hours: e.target.value })}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Weekly Task Goal</label>
              <input
                type="number"
                min="1"
                max="50"
                className="input-field"
                value={form.weekly_goal_tasks}
                onChange={(e) => setForm({ ...form, weekly_goal_tasks: e.target.value })}
              />
            </div>
          </div>
        </div>

        <div className="grid gap-5 md:grid-cols-3 pt-2 border-t border-slate-100 dark:border-slate-800">
          <TagInput
            label="Technical Skills"
            placeholder="e.g. React, SQL, Docker"
            values={form.technical_skills}
            onChange={(v) => setForm({ ...form, technical_skills: v })}
          />
          <TagInput
            label="Programming Languages"
            placeholder="e.g. Python, Java, C++"
            values={form.programming_languages}
            onChange={(v) => setForm({ ...form, programming_languages: v })}
          />
          <TagInput
            label="Areas of Interest"
            placeholder="e.g. AI, Web Apps, IoT"
            values={form.interests}
            onChange={(v) => setForm({ ...form, interests: v })}
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5">Career Goals</label>
          <textarea
            rows={3}
            className="input-field"
            placeholder="Describe what you hope to build, learn, or achieve before graduation..."
            value={form.career_goals}
            onChange={(e) => setForm({ ...form, career_goals: e.target.value })}
          />
        </div>

        <div className="flex justify-end">
          <button type="submit" disabled={saving} className="btn-primary px-6">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
            {saving ? 'Saving...' : 'Save Profile'}
          </button>
        </div>
      </form>

      {/* Granular Skill Proficiency Manager */}
      <div className="card p-6 space-y-4">
        <div>
          <h2 className="font-bold text-slate-900 dark:text-white">Tracked Skills & Proficiency</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Fine-tune your level for each skill to sharpen your Skill Gap Analysis.
          </p>
        </div>

        <form onSubmit={handleAddSkill} className="grid gap-3 sm:grid-cols-4">
          <input
            type="text"
            className="input-field sm:col-span-2"
            placeholder="Add a skill (e.g. FastAPI, Power BI, Git)"
            value={newSkill.name}
            onChange={(e) => setNewSkill({ ...newSkill, name: e.target.value })}
          />
          <select
            className="input-field"
            value={newSkill.proficiency}
            onChange={(e) => setNewSkill({ ...newSkill, proficiency: e.target.value })}
          >
            <option>Beginner</option>
            <option>Intermediate</option>
            <option>Advanced</option>
          </select>
          <button type="submit" className="btn-secondary">
            <Plus className="h-4 w-4" /> Add Skill
          </button>
        </form>

        {skills.length === 0 ? (
          <p className="text-sm text-slate-400 py-4 text-center">No tracked skills yet. Save your profile or add one above.</p>
        ) : (
          <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
            {skills.map((s) => (
              <div
                key={s.id}
                className="flex items-center justify-between gap-2 rounded-xl border border-slate-200/80 px-3.5 py-2.5 dark:border-slate-800"
              >
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-slate-800 dark:text-slate-100 truncate">{s.name}</p>
                  <p className="text-[11px] text-slate-400 capitalize">{s.category} • {s.source}</p>
                </div>
                <div className="flex items-center gap-1.5">
                  <select
                    value={s.proficiency}
                    onChange={(e) => handleSkillProficiency(s.id, e.target.value)}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-medium dark:border-slate-700 dark:bg-slate-800"
                  >
                    <option>Beginner</option>
                    <option>Intermediate</option>
                    <option>Advanced</option>
                  </select>
                  <button
                    type="button"
                    onClick={() => handleDeleteSkill(s.id)}
                    className="p-1 text-slate-400 hover:text-rose-500"
                    aria-label={`Remove ${s.name}`}
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
