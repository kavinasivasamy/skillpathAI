import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import { Layout } from './components/Layout'
import { ProtectedRoute } from './components/ProtectedRoute'
import { LandingPage } from './pages/LandingPage'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { ForgotPasswordPage } from './pages/ForgotPasswordPage'
import { DashboardPage } from './pages/DashboardPage'
import { ProfilePage } from './pages/ProfilePage'
import { CareersPage } from './pages/CareersPage'
import { RoadmapPage } from './pages/RoadmapPage'
import { SkillGapPage } from './pages/SkillGapPage'
import { ResumePage } from './pages/ResumePage'
import { ProjectsPage } from './pages/ProjectsPage'
import { InterviewsPage } from './pages/InterviewsPage'
import { TasksPage } from './pages/TasksPage'
import { MentorChatPage } from './pages/MentorChatPage'
import { AdminPage } from './pages/AdminPage'

function AppPage({ children, requireAdmin = false }) {
  return (
    <ProtectedRoute requireAdmin={requireAdmin}>
      <Layout>{children}</Layout>
    </ProtectedRoute>
  )
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />

            <Route path="/dashboard" element={<AppPage><DashboardPage /></AppPage>} />
            <Route path="/profile" element={<AppPage><ProfilePage /></AppPage>} />
            <Route path="/careers" element={<AppPage><CareersPage /></AppPage>} />
            <Route path="/roadmap" element={<AppPage><RoadmapPage /></AppPage>} />
            <Route path="/skill-gap" element={<AppPage><SkillGapPage /></AppPage>} />
            <Route path="/resume" element={<AppPage><ResumePage /></AppPage>} />
            <Route path="/projects" element={<AppPage><ProjectsPage /></AppPage>} />
            <Route path="/interviews" element={<AppPage><InterviewsPage /></AppPage>} />
            <Route path="/tasks" element={<AppPage><TasksPage /></AppPage>} />
            <Route path="/mentor" element={<AppPage><MentorChatPage /></AppPage>} />
            <Route path="/admin" element={<AppPage requireAdmin><AdminPage /></AppPage>} />

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}
