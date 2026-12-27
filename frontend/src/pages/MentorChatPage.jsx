import { useEffect, useRef, useState } from 'react'
import { Bot, Loader2, Send, Trash2, User } from 'lucide-react'
import { apiRequest } from '../api/client'
import { DemoBanner } from '../components/DemoBanner'

const SUGGESTIONS = [
  'Which skills should I focus on first for placements?',
  'How do I improve my student resume with no internship?',
  'Full Stack Developer ஆக என்ன கற்றுக்கொள்ள வேண்டும்?',
  'என் interview-க்கு எப்படி தயாராவது?',
]

export function MentorChatPage() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [language, setLanguage] = useState('auto')
  const [notice, setNotice] = useState('')
  const [sending, setSending] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const endRef = useRef(null)

  useEffect(() => {
    apiRequest('/chat/history')
      .then((data) => {
        setMessages(data.messages || [])
        if (data.messages?.some((m) => m.is_demo_mode)) {
          setNotice('Demo Mode active: add GEMINI_API_KEY in backend/.env for live Gemini mentoring in English & Tamil.')
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (textToSend) => {
    const text = (textToSend ?? input).trim()
    if (!text || sending) return
    setInput('')
    setError('')
    setSending(true)
    try {
      const res = await apiRequest('/chat/send', {
        method: 'POST',
        body: JSON.stringify({ message: text, language }),
      })
      setMessages((prev) => [...prev, res.user_message, res.assistant_message])
      setNotice(res.notice || '')
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  const handleClear = async () => {
    try {
      await apiRequest('/chat/history', { method: 'DELETE' })
      setMessages([])
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="space-y-4 flex flex-col h-[calc(100vh-8.5rem)] min-h-[520px]">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-slate-900 dark:text-white">
            AI Career Mentor <span className="text-sm font-semibold text-accent-600 dark:text-accent-400">(English & தமிழ்)</span>
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Ask about careers, programming, resources, resumes, projects, or placements in English or Tamil.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            className="input-field py-2 w-auto text-xs font-semibold"
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="auto">Auto Detect (EN/TA)</option>
            <option value="en">English</option>
            <option value="ta">தமிழ் (Tamil)</option>
          </select>
          <button onClick={handleClear} className="btn-secondary py-2 px-3" title="Clear chat">
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>

      <DemoBanner message={notice} />
      {error && <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm text-rose-700">{error}</div>}

      <div className="card flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
          {loading ? (
            <div className="flex h-full items-center justify-center">
              <Loader2 className="h-7 w-7 animate-spin text-brand-600" />
            </div>
          ) : messages.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center space-y-5 px-4">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-600 to-accent-600 text-white shadow-glow">
                <Bot className="h-7 w-7" />
              </div>
              <div>
                <h2 className="font-bold text-lg text-slate-900 dark:text-white">Ask your SkillPath AI Mentor</h2>
                <p className="text-sm text-slate-500 mt-1 max-w-md">
                  Friendly, beginner-focused guidance tailored to your profile—ask in English or Tamil!
                </p>
              </div>
              <div className="grid gap-2 sm:grid-cols-2 max-w-xl w-full">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    onClick={() => sendMessage(s)}
                    className="rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left text-xs font-medium text-slate-700 transition hover:border-brand-300 hover:bg-brand-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            messages.map((m) => (
              <div key={m.id} className={`flex gap-3 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                {m.role === 'assistant' && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand-600 to-accent-600 text-white">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                <div
                  className={`max-w-[82%] rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
                    m.role === 'user'
                      ? 'bg-gradient-to-r from-brand-600 to-accent-600 text-white rounded-br-sm'
                      : 'bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-100 rounded-bl-sm'
                  }`}
                >
                  {m.content}
                </div>
                {m.role === 'user' && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl bg-slate-200 text-slate-600 dark:bg-slate-700 dark:text-slate-200">
                    <User className="h-4 w-4" />
                  </div>
                )}
              </div>
            ))
          )}
          {sending && (
            <div className="flex gap-3 items-center text-xs text-slate-500">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-gradient-to-br from-brand-600 to-accent-600 text-white">
                <Loader2 className="h-4 w-4 animate-spin" />
              </div>
              <span>Thinking...</span>
            </div>
          )}
          <div ref={endRef} />
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault()
            sendMessage()
          }}
          className="border-t border-slate-200/80 dark:border-slate-800 p-3 sm:p-4 flex gap-2.5"
        >
          <input
            type="text"
            className="input-field"
            placeholder="Ask in English or தமிழ் (e.g. How to prepare for placements?)..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={sending}
          />
          <button type="submit" disabled={sending || !input.trim()} className="btn-primary px-5 shrink-0">
            <Send className="h-4 w-4" />
            <span className="hidden sm:inline">Send</span>
          </button>
        </form>
      </div>
    </div>
  )
}
