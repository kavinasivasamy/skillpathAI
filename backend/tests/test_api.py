import io
import os
import sys
import tempfile
from pathlib import Path

# Point tests to an isolated temp SQLite database before importing the app
TMP_DB = Path(tempfile.gettempdir()) / "skillpath_test_suite.db"
if TMP_DB.exists():
    TMP_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TMP_DB.as_posix()}"
os.environ["SECRET_KEY"] = "test-secret-key-for-skillpath-ai-pytest-suite-123456"
os.environ["GEMINI_API_KEY"] = ""
os.environ["ADMIN_EMAIL"] = "admin@test.skillpath.ai"
os.environ["ADMIN_PASSWORD"] = "AdminPass123!"

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient
from fpdf import FPDF
from app.main import app


def _make_sample_pdf_bytes() -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    lines = [
        "Arjun Kumar",
        "arjun.kumar@college.edu | github.com/arjunkumar | +91 9876543210",
        "",
        "Education",
        "B.Tech Computer Science, ABC Engineering College, CGPA 8.7/10 (2023-2027)",
        "",
        "Technical Skills",
        "Python, JavaScript, HTML5, CSS3, React, SQL, Git, FastAPI",
        "",
        "Projects",
        "Campus Event Manager - Built a full stack web portal using React and FastAPI with SQLite.",
        "Student Marks Analyzer - Analyzed semester results using Python and Pandas.",
    ]
    for line in lines:
        if not line:
            pdf.ln(5)
        else:
            pdf.multi_cell(pdf.epw, 8, text=line, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def test_full_skillpath_end_to_end():
    with TestClient(app) as client:
        # 1. Health check
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"
        assert r.json()["mode"] == "demo_mode"

        # 2. Protected routes reject unauthenticated access
        assert client.get("/api/dashboard").status_code == 401
        assert client.get("/api/admin/stats").status_code == 401

        # 3. Register Student A
        reg = client.post(
            "/api/auth/register",
            json={
                "full_name": "Arjun Kumar",
                "email": "arjun@student.edu",
                "password": "Password123!",
                "college_name": "ABC Engineering College",
                "department": "Computer Science",
                "academic_year": "3rd Year",
            },
        )
        assert reg.status_code == 201, reg.text
        token_a = reg.json()["access_token"]
        headers_a = {"Authorization": f"Bearer {token_a}"}

        # Duplicate registration fails with 409
        dup = client.post(
            "/api/auth/register",
            json={"full_name": "Arjun", "email": "arjun@student.edu", "password": "Password123!"},
        )
        assert dup.status_code == 409

        # Login with wrong password fails
        assert client.post("/api/auth/login", json={"email": "arjun@student.edu", "password": "wrong"}).status_code == 401

        # Forgot & reset password flow
        fp = client.post("/api/auth/forgot-password", json={"email": "arjun@student.edu"})
        assert fp.status_code == 200
        dev_token = fp.json()["dev_reset_token"]
        rp = client.post("/api/auth/reset-password", json={"token": dev_token, "new_password": "NewPassword123!"})
        assert rp.status_code == 200
        login_a = client.post("/api/auth/login", json={"email": "arjun@student.edu", "password": "NewPassword123!"})
        assert login_a.status_code == 200
        headers_a = {"Authorization": f"Bearer {login_a.json()['access_token']}"}

        # 4. Profile update & skill sync
        prof = client.put(
            "/api/profile",
            headers=headers_a,
            json={
                "technical_skills": ["React", "HTML5", "CSS3", "Git"],
                "programming_languages": ["Python", "JavaScript"],
                "interests": ["web apps", "backend APIs"],
                "preferred_career": "Full Stack Developer",
                "knowledge_level": "Intermediate",
                "career_goals": "Become a strong Full Stack Developer before campus placements.",
            },
        )
        assert prof.status_code == 200
        assert prof.json()["completion_percentage"] == 100
        assert len(prof.json()["skills"]) >= 6

        # 5. Career recommendations
        recs = client.post("/api/careers/recommend", headers=headers_a, json={})
        assert recs.status_code == 200
        assert len(recs.json()["recommendations"]) >= 4
        assert recs.json()["is_demo_mode"] is True

        # 6. Resume upload & JD comparison
        pdf_bytes = _make_sample_pdf_bytes()
        bad_file = client.post(
            "/api/resumes/upload",
            headers=headers_a,
            files={"file": ("notes.txt", io.BytesIO(b"hello world"), "text/plain")},
        )
        assert bad_file.status_code == 400

        up = client.post(
            "/api/resumes/upload",
            headers=headers_a,
            files={"file": ("arjun_resume.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        )
        assert up.status_code == 201, up.text
        resume_id = up.json()["id"]
        assert up.json()["score"] > 0
        assert "Python" in up.json()["analysis"]["technical_skills"]

        jd = client.post(
            f"/api/resumes/{resume_id}/compare-jd",
            headers=headers_a,
            json={
                "job_description": "We are hiring a Full Stack Developer skilled in Python, FastAPI, React, Docker, PostgreSQL, and Kubernetes for building APIs."
            },
        )
        assert jd.status_code == 200
        assert "Python" in jd.json()["jd_comparison"]["matching_skills"]
        assert "Docker" in jd.json()["jd_comparison"]["missing_skills"]

        # 7. Distinct personalized roadmaps per career goal + progress persistence
        rm_fs = client.post(
            "/api/roadmaps/generate",
            headers=headers_a,
            json={"career_goal": "Full Stack Developer", "knowledge_level": "Intermediate", "available_hours_per_week": 12},
        )
        assert rm_fs.status_code == 201
        rm_fs_id = rm_fs.json()["id"]
        fs_titles = [t["title"] for t in rm_fs.json()["topics"]]

        rm_em = client.post(
            "/api/roadmaps/generate",
            headers=headers_a,
            json={"career_goal": "Embedded Systems Engineer", "knowledge_level": "Beginner", "available_hours_per_week": 8},
        )
        assert rm_em.status_code == 201
        em_titles = [t["title"] for t in rm_em.json()["topics"]]
        assert fs_titles != em_titles

        first_topic_id = rm_fs.json()["topics"][0]["id"]
        tog = client.patch(
            f"/api/roadmaps/{rm_fs_id}/topics/{first_topic_id}",
            headers=headers_a,
            json={"is_completed": True, "time_spent_minutes": 45},
        )
        assert tog.status_code == 200
        assert tog.json()["completed_topics"] == 1
        assert tog.json()["completion_percentage"] > 0

        # 8. Skill gap analysis
        sg = client.get("/api/skill-gap?career=Full%20Stack%20Developer", headers=headers_a)
        assert sg.status_code == 200
        assert sg.json()["total_required"] > 0
        assert len(sg.json()["existing_skills"]) > 0

        # 9. Project recommendations + status update
        pr = client.post("/api/projects/recommend", headers=headers_a, json={"career_goal": "Full Stack Developer", "difficulty_focus": "All"})
        assert pr.status_code == 201
        assert len(pr.json()["projects"]) >= 4
        proj_id = pr.json()["projects"][0]["id"]
        assert client.patch(f"/api/projects/{proj_id}/status", headers=headers_a, json={"status": "in_progress"}).status_code == 200

        # 10. Mock interview + answer evaluation
        iv = client.post(
            "/api/interviews/start",
            headers=headers_a,
            json={"career_role": "Full Stack Developer", "category": "Technical", "difficulty": "Intermediate", "question_count": 2},
        )
        assert iv.status_code == 201
        iv_id = iv.json()["id"]
        ans_id = iv.json()["answers"][0]["id"]
        sub = client.post(
            f"/api/interviews/{iv_id}/answers/{ans_id}",
            headers=headers_a,
            json={"answer": "First, in my React and FastAPI project I handled state and API errors carefully. For example, I validated payloads using Pydantic and used SQLite foreign keys."},
        )
        assert sub.status_code == 200
        assert sub.json()["average_score"] > 0

        # 11. AI Mentor Chatbot (English & Tamil)
        ch_en = client.post("/api/chat/send", headers=headers_a, json={"message": "How do I improve my resume?", "language": "auto"})
        assert ch_en.status_code == 200
        assert ch_en.json()["assistant_message"]["language"] == "en"

        ch_ta = client.post("/api/chat/send", headers=headers_a, json={"message": "என் interview-க்கு எப்படி தயாராவது?", "language": "auto"})
        assert ch_ta.status_code == 200
        assert ch_ta.json()["assistant_message"]["language"] == "ta"

        # 12. Daily tasks + streak
        dt = client.post("/api/tasks/generate", headers=headers_a, json={"count": 3})
        assert dt.status_code == 201
        task_id = dt.json()["tasks"][0]["id"]
        assert client.patch(f"/api/tasks/{task_id}", headers=headers_a, json={"is_completed": True}).status_code == 200
        ov = client.get("/api/tasks", headers=headers_a)
        assert ov.status_code == 200
        assert ov.json()["streak_days"] >= 1

        # 13. Dashboard reflects real data
        dash = client.get("/api/dashboard", headers=headers_a)
        assert dash.status_code == 200
        assert dash.json()["total_skills"] >= 6
        assert dash.json()["streak_days"] >= 1

        # 14. RBAC: Student cannot access admin endpoints; Admin can
        assert client.get("/api/admin/stats", headers=headers_a).status_code == 403
        admin_login = client.post("/api/auth/login", json={"email": "admin@test.skillpath.ai", "password": "AdminPass123!"})
        assert admin_login.status_code == 200
        admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}
        stats = client.get("/api/admin/stats", headers=admin_headers)
        assert stats.status_code == 200
        assert stats.json()["total_students"] >= 1
        assert len(client.get("/api/admin/users", headers=admin_headers).json()["users"]) >= 2

        # 15. User isolation: Student B cannot see Student A's resume
        reg_b = client.post("/api/auth/register", json={"full_name": "Priya", "email": "priya@student.edu", "password": "Password123!"})
        headers_b = {"Authorization": f"Bearer {reg_b.json()['access_token']}"}
        assert client.get(f"/api/resumes/{resume_id}", headers=headers_b).status_code == 404
        assert client.get(f"/api/roadmaps/{rm_fs_id}", headers=headers_b).status_code == 404
