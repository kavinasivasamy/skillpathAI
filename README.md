# SkillPath AI — Personal Career Roadmap & Skill Development Platform

SkillPath AI is a full-stack, AI-powered web application designed to help college students discover suitable career paths, analyze current skills and gaps, generate personalized learning roadmaps, review PDF resumes against job descriptions, build tiered portfolio projects, practice mock interviews, track daily learning tasks/streaks, and chat with a bilingual **English & Tamil** AI career mentor.

---

## Tech Stack

- **Frontend:** React 18, Vite, Tailwind CSS, Lucide React, Recharts, React Router
- **Backend:** Python FastAPI, Pydantic v2, SQLAlchemy ORM, JWT (`PyJWT`), `bcrypt`
- **Database:** SQLite (default local development, structured for clean migration to PostgreSQL)
- **AI Integration:** Google Gemini API (`google-genai`) with transparent, clearly labelled **Demo Mode** when `GEMINI_API_KEY` is not set
- **PDF Parsing:** PyMuPDF (`pymupdf`)

---

## Project Structure

```text
skillpathAI/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point, CORS, error handlers
│   │   ├── config.py            # Env configuration & secrets loading
│   │   ├── database.py          # SQLAlchemy engine & session (SQLite / PostgreSQL)
│   │   ├── models.py            # 15 relational tables with foreign keys & cascades
│   │   ├── schemas.py           # Pydantic request validation schemas
│   │   ├── security.py          # bcrypt hashing, JWT auth, RBAC guards
│   │   ├── seed.py              # Default admin seeding on first boot
│   │   ├── routers/             # REST API routers for every feature module
│   │   └── services/            # Gemini AI service, PyMuPDF parser, career catalog
│   ├── tests/
│   │   └── test_api.py          # End-to-end backend test suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # Fetch client attaching JWT & friendly errors
│   │   ├── components/          # Layout, Logo, DemoBanner, ProtectedRoute
│   │   ├── context/             # AuthContext, ThemeContext (light/dark mode)
│   │   └── pages/               # Landing, Auth, Dashboard, & all 10 feature modules
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
├── database/
│   └── README.md                # SQLite schema & PostgreSQL migration guide
├── .env.example
└── README.md
```

---

## Setup & Installation

### 1. Environment Variables

Copy `.env.example` to `.env` (in the project root or inside `backend/`):

```powershell
Copy-Item .env.example .env
```

Edit `.env` to configure:

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Strong random hex string for JWT signing | Auto-generated locally in `database/.dev_secret_key` |
| `DATABASE_URL` | SQLAlchemy connection string (SQLite or PostgreSQL) | `sqlite:///./database/skillpath_ai.db` |
| `GEMINI_API_KEY` | Google Gemini API key for live AI responses | *(empty — runs in clearly labelled Demo Mode)* |
| `GEMINI_MODEL` | Gemini model name | `gemini-2.5-flash` |
| `MAX_RESUME_SIZE_MB` | Maximum uploaded PDF resume size | `5` |
| `CORS_ORIGINS` | Allowed frontend origins | `http://localhost:5173,http://127.0.0.1:5173` |
| `ADMIN_EMAIL` | Default seeded administrator email | `admin@skillpath.ai` |
| `ADMIN_PASSWORD` | Default seeded administrator password | `ChangeMeAdmin123!` |

> **Important Security Note:** Never commit `.env` or expose `GEMINI_API_KEY` in frontend code. All Gemini calls run strictly through the FastAPI backend.

### 2. Backend Setup (FastAPI)

```powershell
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- API base URL: `http://localhost:8000/api`
- Interactive Swagger docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/health`

### 3. Frontend Setup (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

*(Note: If Node.js is not on your system PATH, this workspace also includes a portable Node.js 22 runtime under `.tools\node-v22.14.0-win-x64\`.)*

- App URL: `http://localhost:5173`
- Vite automatically proxies `/api` requests to `http://localhost:8000`.

---

## Live AI Mode vs. Demo Mode

- **Live AI Mode:** Set a valid `GEMINI_API_KEY` in `.env` and restart the backend. Career recommendations, resume analysis, JD comparison, personalized roadmaps, skill gap tips, project recommendations, mock interview evaluations, daily tasks, and English/Tamil mentoring will all use Google Gemini live.
- **Demo Mode:** If `GEMINI_API_KEY` is blank or unavailable, the app displays an honest amber **Demo Mode** banner and serves profile-tailored, career-specific fallback guidance extracted from the user's real inputs/PDFs—never pretending sample results are live AI outputs.

---

## Key Features

1. **Landing Page:** Modern SaaS design (blue/purple/white, light & dark mode), hero CTA, features, How It Works, student benefits, clearly labelled sample testimonials, footer.
2. **Authentication & RBAC:** Registration, login, logout, forgot/reset password flow, bcrypt hashing, JWT sessions, protected student & admin routes.
3. **Student Profile & Skills:** Edit college, department, year, technical skills, languages, interests, career goals, daily study hours, and skill proficiency levels.
4. **AI Career Recommendations:** 8+ core tech career paths with match percentages, explanations, skills, tools, projects, learning resources, and non-guarantee disclaimers.
5. **AI Resume Analyzer & JD Comparison:** Validates PDF files (`%PDF-` magic header + size limit), extracts real text via PyMuPDF, detects sections/skills/education/projects, scores honestly without inventing experience, and compares resumes with pasted job descriptions.
6. **Personalized Learning Roadmaps:** Generates distinct, ordered roadmaps per target career and knowledge level, complete with objectives, exercises, mini-projects, resources, and database-backed completion tracking.
7. **Skill Gap Analysis:** Visual Recharts charts comparing existing vs. missing skills across Beginner, Intermediate, and Advanced proficiency levels with priority recommendations.
8. **Project Recommendations:** Tiered Beginner, Intermediate, and Advanced portfolio projects with problem statements, technologies, outcomes, skills gained, and status tracking.
9. **Mock Interviews:** Technical, HR, Programming, and Aptitude rounds with scoring, strengths, weaknesses, improvements, sample answers, and saved history.
10. **Bilingual AI Career Mentor Chatbot:** English and Tamil (`தமிழ்`) auto-detect mentoring with persisted conversation history.
11. **Daily Learning Tasks & Streaks:** AI-generated & manual daily tasks, completion toggles, weekly goals, 7-day completion chart, and streak tracking.
12. **Admin Panel:** Protected by RBAC—shows student stats, active users, feature usage analytics, popular career goals, and user enable/disable/role controls.

---

## Running Automated Tests

From the project root:

```powershell
python -m pytest backend/tests/test_api.py -v
```

To create a production build of the frontend:

```powershell
cd frontend
npm run build
```

---

## PostgreSQL Migration

See [database/README.md](./database/README.md) for switching `DATABASE_URL` from SQLite to PostgreSQL without modifying any application models.
