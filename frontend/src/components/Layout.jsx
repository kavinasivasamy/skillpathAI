import { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import {
  BarChart3,
  Briefcase,
  CheckSquare,
  FileText,
  FolderGit2,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  MessageSquareHeart,
  Mic,
  Moon,
  Shield,
  Sparkles,
  Sun,
  UserCircle,
  X,
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'
import { Logo } from './Logo'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/profile', label: 'Student Profile', icon: UserCircle },
  { to: '/careers', label: 'Career Match', icon: Briefcase },
  { to: '/roadmap', label: 'Learning Roadmap', icon: Map },
  { to: '/skill-gap', label: 'Skill Gap Analysis', icon: BarChart3 },
  { to: '/resume', label: 'Resume Analyzer', icon: FileText },
  { to: '/projects', label: 'Projects', icon: FolderGit2 },
  { to: '/interviews', label: 'Mock Interviews', icon: Mic },
  { to: '/tasks', label: 'Daily Tasks', icon: CheckSquare },
  { to: '/mentor', label: 'AI Mentor (EN/TA)', icon: MessageSquareHeart },
]

export function Layout({ children }) {
  const { user, logout, aiConfigured } = useAuth()
  const { dark, toggleTheme } = useTheme()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const allNav = user?.role === 'admin' ? [...navItems, { to: '/admin', label: 'Admin Panel', icon: Shield }] : navItems

  const sidebarContent = (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between px-5 py-5 border-b border-slate-200/80 dark:border-slate-800">
        <NavLink to="/dashboard" onClick={() => setSidebarOpen(false)}>
          <Logo size="md" />
        </NavLink>
        <button
          onClick={() => setSidebarOpen(false)}
          className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden"
          aria-label="Close navigation"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {allNav.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all duration-150 ${
                isActive
                  ? 'bg-gradient-to-r from-brand-600/10 to-accent-600/10 text-brand-700 dark:from-brand-500/20 dark:to-accent-500/20 dark:text-brand-300 shadow-sm'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/80 dark:hover:text-slate-100'
              }`
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-slate-200/80 p-4 dark:border-slate-800 space-y-3">
        <div
          className={`rounded-xl px-3 py-2 text-xs font-medium flex items-center gap-2 ${
            aiConfigured
              ? 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/50 dark:text-emerald-300'
              : 'bg-amber-50 text-amber-800 dark:bg-amber-950/40 dark:text-amber-300'
          }`}
        >
          <Sparkles className="h-3.5 w-3.5 shrink-0" />
          <span>{aiConfigured ? 'Gemini Live AI Active' : 'Demo Mode (No API Key)'}</span>
        </div>

        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium text-slate-600 transition hover:bg-rose-50 hover:text-rose-600 dark:text-slate-400 dark:hover:bg-rose-950/40 dark:hover:text-rose-400"
        >
          <LogOut className="h-4 w-4" />
          <span>Log out</span>
        </button>
      </div>
    </div>
  )

  const initials = (user?.full_name || 'S')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 border-r border-slate-200/80 bg-white dark:border-slate-800 dark:bg-slate-900 z-30">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm" onClick={() => setSidebarOpen(false)} />
          <aside className="relative w-72 max-w-[85vw] bg-white dark:bg-slate-900 shadow-2xl z-10 h-full">
            {sidebarContent}
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 lg:pl-64 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200/80 bg-white/85 px-4 backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/85 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="rounded-xl p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800 lg:hidden"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:block text-sm text-slate-500 dark:text-slate-400">
              Your personal career command center
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleTheme}
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:bg-slate-700"
              aria-label="Toggle light/dark mode"
            >
              {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-brand-600" />}
            </button>

            <NavLink
              to="/profile"
              className="flex items-center gap-2.5 rounded-xl border border-slate-200/80 bg-slate-50 px-2.5 py-1.5 transition hover:border-brand-300 dark:border-slate-700 dark:bg-slate-800/80"
            >
              <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-gradient-to-br from-brand-600 to-accent-600 text-xs font-bold text-white">
                {initials}
              </div>
              <div className="hidden sm:block text-left leading-tight">
                <p className="text-xs font-semibold text-slate-800 dark:text-slate-100 max-w-[130px] truncate">
                  {user?.full_name}
                </p>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 capitalize">{user?.role}</p>
              </div>
            </NavLink>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto animate-fade-in">
          {children}
        </main>
      </div>
    </div>
  )
}
