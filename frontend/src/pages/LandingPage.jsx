import { Link } from 'react-router-dom'
import {
  ArrowRight,
  BarChart3,
  Briefcase,
  CheckCircle2,
  Compass,
  FileText,
  FolderGit2,
  GraduationCap,
  Map,
  MessageSquareHeart,
  Mic,
  Moon,
  Sparkles,
  Sun,
  Target,
  TrendingUp,
} from 'lucide-react'
import { Logo } from '../components/Logo'
import { useTheme } from '../context/ThemeContext'
import { useAuth } from '../context/AuthContext'

const features = [
  {
    icon: Briefcase,
    title: 'AI Career Recommendations',
    desc: 'Discover career paths matched to your college department, interests, skills, and goals—with clear reasoning.',
    color: 'from-blue-500 to-cyan-500',
  },
  {
    icon: Map,
    title: 'Personalized Learning Roadmaps',
    desc: 'Get ordered, week-by-week topics tailored to your career target, knowledge level, and available study hours.',
    color: 'from-brand-600 to-accent-600',
  },
  {
    icon: FileText,
    title: 'PDF Resume Analyzer & JD Match',
    desc: 'Upload your PDF resume to extract skills, spot missing sections, and compare against real job descriptions.',
    color: 'from-accent-600 to-fuchsia-500',
  },
  {
    icon: BarChart3,
    title: 'Skill Gap Analysis',
    desc: 'Visualize existing vs missing skills across beginner, intermediate, and advanced levels with priority focus lists.',
    color: 'from-indigo-500 to-brand-500',
  },
  {
    icon: Mic,
    title: 'Interactive Mock Interviews',
    desc: 'Practice Technical, HR, Programming, and Aptitude rounds with constructive feedback and sample answers.',
    color: 'from-violet-600 to-purple-500',
  },
  {
    icon: MessageSquareHeart,
    title: 'Bilingual AI Career Mentor',
    desc: 'Ask career, project, resume, and placement questions anytime in English or Tamil.',
    color: 'from-sky-500 to-brand-600',
  },
]

const steps = [
  {
    num: '01',
    title: 'Build Your Student Profile',
    desc: 'Enter your college, department, current skills, programming languages, interests, and career goals.',
  },
  {
    num: '02',
    title: 'Analyze & Discover Paths',
    desc: 'Explore matched career recommendations, run a skill gap analysis, and review your resume against target roles.',
  },
  {
    num: '03',
    title: 'Follow Your Custom Roadmap',
    desc: 'Complete structured topics, ship portfolio projects, finish daily learning tasks, and track streaks.',
  },
  {
    num: '04',
    title: 'Prepare & Practice Interviews',
    desc: 'Rehearse with AI mock interviews and ask your English/Tamil mentor whenever you get stuck.',
  },
]

const benefits = [
  'Stop guessing what to learn next—follow one clear, structured plan.',
  'Turn classroom skills into interview-ready portfolio projects.',
  'Keep an honest, ATS-readable resume with zero fabricated claims.',
  'Track weekly study consistency, streaks, and topic mastery visually.',
  'Ask doubts comfortably in English or Tamil without hesitation.',
  'Separate personal workspaces keeping your resumes and progress private.',
]

const sampleTestimonials = [
  {
    quote:
      'Seeing the exact gap between my current Python skills and Full Stack roles helped me focus my semester instead of jumping between random tutorials.',
    name: 'Karthik R.',
    role: '3rd Year B.Tech CSE (Sample)',
  },
  {
    quote:
      'The resume comparison highlighted missing sections and keywords I could genuinely back up with my mini-projects. The mock interviews boosted my confidence.',
    name: 'Divya S.',
    role: 'Final Year ECE (Sample)',
  },
  {
    quote:
      'Being able to ask placement questions in Tamil made complex technical concepts feel much less intimidating while preparing for campus drives.',
    name: 'Vignesh M.',
    role: '2nd Year B.Sc CS (Sample)',
  },
]

export function LandingPage() {
  const { dark, toggleTheme } = useTheme()
  const { user } = useAuth()

  return (
    <div className="min-h-screen bg-white text-slate-900 dark:bg-slate-950 dark:text-slate-100">
      {/* Header */}
      <header className="sticky top-0 z-40 border-b border-slate-200/70 bg-white/85 backdrop-blur-md dark:border-slate-800/80 dark:bg-slate-950/85">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Link to="/">
            <Logo size="md" />
          </Link>

          <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600 dark:text-slate-300">
            <a href="#features" className="hover:text-brand-600 dark:hover:text-brand-400 transition">Features</a>
            <a href="#how-it-works" className="hover:text-brand-600 dark:hover:text-brand-400 transition">How It Works</a>
            <a href="#benefits" className="hover:text-brand-600 dark:hover:text-brand-400 transition">Benefits</a>
            <a href="#testimonials" className="hover:text-brand-600 dark:hover:text-brand-400 transition">Stories</a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleTheme}
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-600 hover:bg-slate-100 dark:border-slate-800 dark:text-slate-300 dark:hover:bg-slate-800"
              aria-label="Toggle theme"
            >
              {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-brand-600" />}
            </button>

            {user ? (
              <Link to="/dashboard" className="btn-primary py-2 px-4">
                Dashboard <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="hidden sm:inline-flex text-sm font-semibold text-slate-700 hover:text-brand-600 dark:text-slate-200 px-3 py-2">
                  Log in
                </Link>
                <Link to="/register" className="btn-primary py-2 px-4">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="pointer-events-none absolute inset-0 -z-10">
          <div className="absolute -top-24 left-1/2 h-[420px] w-[720px] -translate-x-1/2 rounded-full bg-gradient-to-tr from-brand-200/45 via-accent-200/35 to-sky-100/40 blur-3xl dark:from-brand-900/30 dark:via-accent-900/25 dark:to-transparent" />
        </div>

        <div className="mx-auto max-w-7xl px-4 py-20 sm:px-6 sm:py-28 lg:px-8">
          <div className="mx-auto max-w-3xl text-center animate-slide-up">
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-brand-200 bg-brand-50/80 px-4 py-1.5 text-xs font-semibold text-brand-700 dark:border-brand-800/70 dark:bg-brand-950/60 dark:text-brand-300">
              <Sparkles className="h-3.5 w-3.5" />
              Built for College Students • Powered by Google Gemini AI
            </div>

            <h1 className="font-display text-4xl font-extrabold tracking-tight text-slate-900 sm:text-6xl dark:text-white leading-[1.12]">
              Discover Your Potential.{' '}
              <span className="bg-gradient-to-r from-brand-600 to-accent-600 bg-clip-text text-transparent">
                Build Your Career.
              </span>
            </h1>

            <p className="mt-6 text-lg leading-relaxed text-slate-600 dark:text-slate-300">
              SkillPath AI helps college students pick the right career path, uncover missing skills,
              follow personalized learning roadmaps, sharpen resumes, and prepare for interviews—all in one
              modern workspace.
            </p>

            <div className="mt-10 flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link to={user ? '/dashboard' : '/register'} className="btn-primary px-7 py-3.5 text-base w-full sm:w-auto">
                Get Started <ArrowRight className="h-4 w-4" />
              </Link>
              <a href="#features" className="btn-secondary px-7 py-3.5 text-base w-full sm:w-auto">
                Explore Features
              </a>
            </div>
          </div>

          {/* Preview Strip */}
          <div className="mt-16 grid gap-4 sm:grid-cols-3 max-w-4xl mx-auto">
            {[
              { icon: Target, label: '8 Core Career Paths', sub: 'Full Stack, AI/ML, Embedded, Cloud & more' },
              { icon: FolderGit2, label: 'Tiered Portfolio Projects', sub: 'Beginner, Intermediate & Advanced builds' },
              { icon: TrendingUp, label: 'Real Progress Analytics', sub: 'Readiness scores, streaks & Recharts views' },
            ].map(({ icon: Icon, label, sub }) => (
              <div key={label} className="card p-5 flex items-start gap-3.5">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand-50 to-accent-50 text-brand-600 dark:from-brand-950/60 dark:to-accent-950/60 dark:text-brand-300">
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <p className="font-semibold text-sm text-slate-900 dark:text-white">{label}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{sub}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 bg-slate-50/70 dark:bg-slate-900/40 border-y border-slate-200/70 dark:border-slate-800/80">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl mx-auto text-center mb-14">
            <p className="text-xs font-bold uppercase tracking-wider text-brand-600 dark:text-brand-400">Platform Features</p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight sm:text-4xl">
              Everything you need from campus to career
            </h2>
            <p className="mt-3 text-slate-600 dark:text-slate-400">
              Honest, actionable AI guidance backed by real database progress tracking.
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {features.map(({ icon: Icon, title, desc, color }) => (
              <div key={title} className="card p-6 hover:-translate-y-0.5 hover:border-brand-200 dark:hover:border-brand-800/80">
                <div className={`inline-flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br ${color} text-white shadow-sm mb-4`}>
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">{title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-400">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl mx-auto text-center mb-14">
            <p className="text-xs font-bold uppercase tracking-wider text-accent-600 dark:text-accent-400">How It Works</p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight sm:text-4xl">
              Four clear steps to steady growth
            </h2>
          </div>

          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map((s) => (
              <div key={s.num} className="card p-6 relative">
                <span className="font-display text-3xl font-extrabold bg-gradient-to-r from-brand-600/30 to-accent-600/30 bg-clip-text text-transparent">
                  {s.num}
                </span>
                <h3 className="mt-3 text-base font-bold text-slate-900 dark:text-white">{s.title}</h3>
                <p className="mt-2 text-sm text-slate-600 dark:text-slate-400 leading-relaxed">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits */}
      <section id="benefits" className="py-20 bg-slate-50/70 dark:bg-slate-900/40 border-y border-slate-200/70 dark:border-slate-800/80">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 grid gap-12 lg:grid-cols-2 items-center">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-brand-600 dark:text-brand-400">Benefits for Students</p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight sm:text-4xl">
              Designed for clarity, not overwhelm
            </h2>
            <p className="mt-4 text-slate-600 dark:text-slate-400 leading-relaxed">
              SkillPath AI avoids exaggerated promises and generic checklists. Instead, it anchors every recommendation to your real skills, uploaded resume, and weekly pace.
            </p>
            <div className="mt-8">
              <Link to={user ? '/dashboard' : '/register'} className="btn-primary">
                Create Free Student Account <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>

          <div className="card p-6 sm:p-8 space-y-4">
            {benefits.map((b) => (
              <div key={b} className="flex items-start gap-3">
                <CheckCircle2 className="h-5 w-5 text-brand-600 dark:text-accent-400 shrink-0 mt-0.5" />
                <p className="text-sm font-medium text-slate-700 dark:text-slate-200">{b}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Sample Testimonials */}
      <section id="testimonials" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl mx-auto text-center mb-12">
            <p className="text-xs font-bold uppercase tracking-wider text-accent-600 dark:text-accent-400">
              Sample Student Stories
            </p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight sm:text-4xl">
              How students use SkillPath AI
            </h2>
            <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
              Note: The testimonials below are clearly labelled sample content illustrating typical student workflows.
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-3">
            {sampleTestimonials.map((t) => (
              <div key={t.name} className="card p-6 flex flex-col justify-between">
                <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">“{t.quote}”</p>
                <div className="mt-6 flex items-center gap-3 border-t border-slate-100 pt-4 dark:border-slate-800">
                  <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-brand-600 to-accent-600 text-xs font-bold text-white">
                    <GraduationCap className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold text-slate-900 dark:text-white">{t.name}</p>
                    <p className="text-xs text-slate-500 dark:text-slate-400">{t.role}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200/80 bg-slate-50 py-12 dark:border-slate-800 dark:bg-slate-900/60">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 grid gap-8 md:grid-cols-3">
          <div>
            <Logo size="md" />
            <p className="mt-3 text-sm text-slate-500 dark:text-slate-400 max-w-xs">
              AI-powered career roadmap, skill gap, resume, and interview preparation platform for college students.
            </p>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">Platform</h4>
            <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-400">
              <li><a href="#features" className="hover:text-brand-600">Features</a></li>
              <li><a href="#how-it-works" className="hover:text-brand-600">How It Works</a></li>
              <li><Link to="/register" className="hover:text-brand-600">Create Account</Link></li>
              <li><Link to="/login" className="hover:text-brand-600">Log In</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-900 dark:text-white mb-3">Contact & Disclaimer</h4>
            <p className="text-sm text-slate-600 dark:text-slate-400">support@skillpath.ai</p>
            <p className="mt-2 text-xs text-slate-500 dark:text-slate-500">
              AI recommendations are exploratory guidance and do not guarantee specific jobs or outcomes.
            </p>
          </div>
        </div>
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 mt-8 pt-6 border-t border-slate-200/70 dark:border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500">
          <span>© {new Date().getFullYear()} SkillPath AI. All rights reserved.</span>
          <span className="inline-flex items-center gap-1.5">
            <Compass className="h-3.5 w-3.5 text-brand-500" /> Built for student career clarity
          </span>
        </div>
      </footer>
    </div>
  )
}
