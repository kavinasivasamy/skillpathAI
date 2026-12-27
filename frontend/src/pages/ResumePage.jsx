import { useEffect, useState } from 'react'
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Loader2,
  SearchCode,
  Trash2,
  UploadCloud,
} from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

export function ResumePage() {
  const [resumes, setResumes] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [comparing, setComparing] = useState(false)
  const [jdText, setJdText] = useState('')
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async () => {
    try {
      const data = await apiRequest('/resumes')
      const list = data.resumes || []
      setResumes(list)
      if (list.length > 0 && !selectedId) setSelectedId(list[0].id)
      if (list.some((r) => r.is_demo_mode)) {
        setNotice('Showing Demo Mode heuristic analysis extracted from your PDF. Add GEMINI_API_KEY in backend/.env for live Gemini review.')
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

  const active = resumes.find((r) => r.id === selectedId) || resumes[0]

  const handleUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    e.target.value = ''
    setError('')
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please upload a PDF file (.pdf).')
      return
    }
    setUploading(true)
    try {
      const fd = new FormData()
      fd.append('file', file)
      const created = await apiRequest('/resumes/upload', { method: 'POST', body: fd })
      setResumes((prev) => [created, ...prev])
      setSelectedId(created.id)
      setNotice(created.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  const handleCompareJD = async (e) => {
    e.preventDefault()
    if (!active || jdText.trim().length < 30) {
      setError('Please paste a job description of at least 30 characters.')
      return
    }
    setComparing(true)
    setError('')
    try {
      const res = await apiRequest(`/resumes/${active.id}/compare-jd`, {
        method: 'POST',
        body: JSON.stringify({ job_description: jdText }),
      })
      setResumes((prev) =>
        prev.map((r) => (r.id === active.id ? { ...r, jd_comparison: res.jd_comparison } : r))
      )
      setNotice(res.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setComparing(false)
    }
  }

  const handleDelete = async (id) => {
    try {
      await apiRequest(`/resumes/${id}`, { method: 'DELETE' })
      const next = resumes.filter((r) => r.id !== id)
      setResumes(next)
      setSelectedId(next[0]?.id || null)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">AI Resume Analyzer</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Upload your PDF resume for honest analysis—we never invent skills or experience missing from your document.
          </p>
        </div>

        <label className="btn-primary cursor-pointer shrink-0">
          {uploading ? <Loader2 className="h-4 w-4 animate-spin" /> : <UploadCloud className="h-4 w-4" />}
          {uploading ? 'Analyzing PDF...' : 'Upload PDF Resume'}
          <input type="file" accept=".pdf,application/pdf" className="hidden" onChange={handleUpload} disabled={uploading} />
        </label>
      </div>

      <DemoBanner message={notice} />

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:border-rose-900/60 dark:bg-rose-950/50 dark:text-rose-300">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex h-60 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-brand-600" />
        </div>
      ) : resumes.length === 0 ? (
        <div className="card p-12 text-center space-y-3 border-dashed border-2">
          <FileText className="h-10 w-10 text-brand-500 mx-auto" />
          <h3 className="font-bold text-lg text-slate-900 dark:text-white">Upload your first resume</h3>
          <p className="text-sm text-slate-500 max-w-md mx-auto">
            Upload a text-based PDF (max 5 MB) to extract skills, spot missing sections, see your score, and compare with any job description.
          </p>
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          {/* Sidebar list */}
          <div className="lg:col-span-4 space-y-2.5">
            {resumes.map((r) => (
              <div
                key={r.id}
                onClick={() => setSelectedId(r.id)}
                className={`card p-4 cursor-pointer flex items-center justify-between gap-2 ${
                  active?.id === r.id ? 'ring-2 ring-brand-500 border-brand-400' : 'hover:border-brand-200'
                }`}
              >
                <div className="min-w-0">
                  <p className="text-sm font-semibold text-slate-900 dark:text-white truncate">{r.filename}</p>
                  <p className="text-xs text-slate-400">
                    {r.page_count} page(s) • Score {r.score}/100
                  </p>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    handleDelete(r.id)
                  }}
                  className="p-1.5 text-slate-400 hover:text-rose-500"
                  aria-label="Delete resume"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>

          {/* Active Resume Details */}
          {active && (
            <div className="lg:col-span-8 space-y-5">
              <div className="card p-6 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h2 className="font-display text-xl font-bold text-slate-900 dark:text-white">{active.filename}</h2>
                    <p className="text-xs text-slate-500">
                      {active.analysis?.word_count || 0} words extracted • {active.page_count} page(s)
                    </p>
                  </div>
                  <div className="text-center rounded-2xl bg-gradient-to-br from-brand-600 to-accent-600 px-5 py-3 text-white">
                    <p className="font-display text-2xl font-extrabold">{active.score}</p>
                    <p className="text-[10px] uppercase tracking-wider text-blue-100">Resume Score</p>
                  </div>
                </div>

                {/* Score breakdown */}
                {active.analysis?.score_breakdown && (
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    {Object.entries(active.analysis.score_breakdown).map(([k, v]) => (
                      <div key={k} className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800/60">
                        <p className="text-[11px] capitalize text-slate-500">{k.replace('_', ' ')}</p>
                        <p className="text-lg font-bold text-slate-900 dark:text-white">{v}%</p>
                      </div>
                    ))}
                  </div>
                )}

                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white mb-2">Detected Technical Skills</h3>
                  <div className="flex flex-wrap gap-1.5">
                    {(active.analysis?.technical_skills || []).length === 0 ? (
                      <span className="text-xs text-slate-400">No recognizable skills found in extracted text.</span>
                    ) : (
                      active.analysis.technical_skills.map((s) => (
                        <span key={s} className="badge bg-brand-50 text-brand-700 dark:bg-brand-950/60 dark:text-brand-300">
                          {s}
                        </span>
                      ))
                    )}
                  </div>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 text-xs">
                  <div>
                    <h3 className="font-bold text-emerald-700 dark:text-emerald-400 flex items-center gap-1.5 mb-2">
                      <CheckCircle2 className="h-4 w-4" /> Present Sections
                    </h3>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-300">
                      {(active.analysis?.present_sections || []).map((s) => <li key={s}>• {s}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="font-bold text-amber-700 dark:text-amber-400 flex items-center gap-1.5 mb-2">
                      <AlertCircle className="h-4 w-4" /> Missing / Weak Sections
                    </h3>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-300">
                      {(active.analysis?.missing_sections || []).length === 0 ? (
                        <li className="text-emerald-600">All major sections detected!</li>
                      ) : (
                        active.analysis.missing_sections.map((s) => <li key={s}>• {s}</li>)
                      )}
                    </ul>
                  </div>
                </div>

                <div className="grid gap-4 sm:grid-cols-2 text-xs pt-3 border-t border-slate-100 dark:border-slate-800">
                  <div>
                    <h3 className="font-bold text-slate-900 dark:text-white mb-1.5">Education Extracted</h3>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-400">
                      {(active.analysis?.education || []).map((e, i) => <li key={i}>{e}</li>)}
                    </ul>
                  </div>
                  <div>
                    <h3 className="font-bold text-slate-900 dark:text-white mb-1.5">Projects & Experience</h3>
                    <ul className="space-y-1 text-slate-600 dark:text-slate-400">
                      {(active.analysis?.projects_and_experience || []).map((p, i) => <li key={i}>{p}</li>)}
                    </ul>
                  </div>
                </div>

                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white mb-2">Improvement Suggestions</h3>
                  <ul className="space-y-1.5 text-xs text-slate-700 dark:text-slate-300 list-disc pl-4">
                    {(active.analysis?.suggestions || []).map((sug, i) => <li key={i}>{sug}</li>)}
                  </ul>
                </div>
              </div>

              {/* Job Description Comparator */}
              <div className="card p-6 space-y-4">
                <h3 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <SearchCode className="h-5 w-5 text-accent-500" /> Compare Resume with Job Description
                </h3>
                <form onSubmit={handleCompareJD} className="space-y-3">
                  <textarea
                    rows={4}
                    className="input-field"
                    placeholder="Paste a target internship or job description here..."
                    value={jdText}
                    onChange={(e) => setJdText(e.target.value)}
                  />
                  <button type="submit" disabled={comparing} className="btn-primary">
                    {comparing && <Loader2 className="h-4 w-4 animate-spin" />}
                    {comparing ? 'Comparing...' : 'Compare with Job Description'}
                  </button>
                </form>

                {active.jd_comparison && (
                  <div className="space-y-4 pt-4 border-t border-slate-100 dark:border-slate-800">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-semibold text-slate-700 dark:text-slate-200">JD Keyword & Skill Match</span>
                      <span className="text-xl font-extrabold text-brand-600 dark:text-brand-400">
                        {active.jd_comparison.match_percentage}%
                      </span>
                    </div>
                    <div className="grid gap-4 sm:grid-cols-2 text-xs">
                      <div>
                        <p className="font-bold text-emerald-700 dark:text-emerald-400 mb-1.5">Matching Skills</p>
                        <div className="flex flex-wrap gap-1.5">
                          {(active.jd_comparison.matching_skills || []).length === 0 ? (
                            <span className="text-slate-400">No direct overlaps found.</span>
                          ) : (
                            active.jd_comparison.matching_skills.map((s) => (
                              <span key={s} className="badge bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300">
                                {s}
                              </span>
                            ))
                          )}
                        </div>
                      </div>
                      <div>
                        <p className="font-bold text-rose-700 dark:text-rose-400 mb-1.5">Missing Skills</p>
                        <div className="flex flex-wrap gap-1.5">
                          {(active.jd_comparison.missing_skills || []).length === 0 ? (
                            <span className="text-emerald-600">All listed JD skills found!</span>
                          ) : (
                            active.jd_comparison.missing_skills.map((s) => (
                              <span key={s} className="badge bg-rose-50 text-rose-700 dark:bg-rose-950/50 dark:text-rose-300">
                                {s}
                              </span>
                            ))
                          )}
                        </div>
                      </div>
                    </div>
                    <div>
                      <p className="text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Relevant Keywords</p>
                      <p className="text-xs text-slate-500">{(active.jd_comparison.relevant_keywords || []).join(', ')}</p>
                    </div>
                    <div>
                      <p className="text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Tailoring Recommendations</p>
                      <ul className="list-disc pl-4 space-y-1 text-xs text-slate-600 dark:text-slate-400">
                        {(active.jd_comparison.recommendations || []).map((rec, i) => <li key={i}>{rec}</li>)}
                      </ul>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
