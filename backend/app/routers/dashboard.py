from datetime import date, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import (
    ActivityLog,
    DailyTask,
    LearningProgress,
    LearningRoadmap,
    MockInterview,
    ProjectRecommendation,
    Resume,
    Skill,
    StudentProfile,
    User,
)
from app.routers.tasks import compute_learning_streak
from app.security import get_current_user
from app.services.career_data import get_career_entry, skills_match

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
def get_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    skills = db.query(Skill).filter(Skill.user_id == current_user.id).all()
    career_goal = (profile.preferred_career if profile else "") or "Not selected yet"

    active_roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id, LearningRoadmap.is_active == True)  # noqa: E712
        .first()
    )
    topics = active_roadmap.topics if active_roadmap else []
    total_topics = len(topics)
    completed_topics = sum(1 for t in topics if t.is_completed)
    pending_topics = total_topics - completed_topics
    roadmap_pct = round((completed_topics / total_topics) * 100, 1) if total_topics else 0.0
    next_topic = next((t for t in topics if not t.is_completed), None)

    # Latest resume score & interview score
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    interviews = db.query(MockInterview).filter(MockInterview.user_id == current_user.id).all()
    avg_interview_score = (
        round(sum(iv.average_score for iv in interviews if iv.average_score > 0) / max(sum(1 for iv in interviews if iv.average_score > 0), 1), 1)
        if any(iv.average_score > 0 for iv in interviews)
        else 0.0
    )

    # Career readiness indicator (composite of skills coverage, roadmap, resume, interview)
    user_skill_names = [s.name for s in skills]
    if career_goal != "Not selected yet":
        _, info = get_career_entry(career_goal)
        matched_count = sum(1 for req in info["required_skills"] if any(skills_match(us, req) for us in user_skill_names))
        skill_coverage_pct = (matched_count / max(len(info["required_skills"]), 1)) * 100
    else:
        skill_coverage_pct = min(100.0, len(user_skill_names) * 10.0)

    resume_component = latest_resume.score if latest_resume else 0.0
    readiness = round(
        skill_coverage_pct * 0.40 + roadmap_pct * 0.30 + resume_component * 0.15 + avg_interview_score * 0.15,
        1,
    )

    # Weekly learning progress (last 7 days)
    today = date.today()
    weekly_progress = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        tasks_done = (
            db.query(DailyTask)
            .filter(
                DailyTask.user_id == current_user.id,
                DailyTask.task_date == d,
                DailyTask.is_completed == True,  # noqa: E712
            )
            .count()
        )
        topics_done = (
            db.query(LearningProgress)
            .filter(
                LearningProgress.user_id == current_user.id,
                LearningProgress.recorded_date == d,
                LearningProgress.status == "completed",
            )
            .count()
        )
        weekly_progress.append({
            "day": d.strftime("%a"),
            "date": d.isoformat(),
            "tasks_completed": tasks_done,
            "topics_completed": topics_done,
            "total_score": tasks_done + topics_done * 2,
        })

    # Recent activities
    activities = (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == current_user.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(8)
        .all()
    )

    # Actionable AI/system recommendations based on real user state
    smart_tips = []
    if not profile or not profile.college_name or not profile.department:
        smart_tips.append({"title": "Complete your student profile", "action": "/profile", "description": "Add your college, department, skills, and goals for sharper recommendations."})
    if career_goal == "Not selected yet":
        smart_tips.append({"title": "Discover your ideal career path", "action": "/careers", "description": "Run AI Career Recommendations to pick a target role."})
    if not active_roadmap:
        smart_tips.append({"title": "Generate your learning roadmap", "action": "/roadmap", "description": "Turn your target career into ordered weekly milestones."})
    if not latest_resume:
        smart_tips.append({"title": "Upload your resume for analysis", "action": "/resume", "description": "Check missing sections, extracted skills, and job match score."})
    if not interviews:
        smart_tips.append({"title": "Try a mock interview session", "action": "/interviews", "description": "Practice Technical, HR, Programming, or Aptitude questions with feedback."})
    if not smart_tips:
        smart_tips.append({"title": "Keep your streak alive!", "action": "/tasks", "description": f"Finish today's tasks and complete '{next_topic.title if next_topic else 'your next capstone milestone'}'."})

    projects_completed = (
        db.query(ProjectRecommendation)
        .filter(ProjectRecommendation.user_id == current_user.id, ProjectRecommendation.status == "completed")
        .count()
    )

    return {
        "welcome_name": current_user.full_name,
        "career_goal": career_goal,
        "career_readiness": readiness,
        "skill_coverage_pct": round(skill_coverage_pct, 1),
        "total_skills": len(skills),
        "roadmap_completion_pct": roadmap_pct,
        "completed_topics": completed_topics,
        "pending_topics": pending_topics,
        "total_topics": total_topics,
        "active_roadmap_title": active_roadmap.title if active_roadmap else None,
        "next_task": (
            {"title": next_topic.title, "duration": next_topic.estimated_duration, "link": "/roadmap"}
            if next_topic
            else {"title": "Generate or review your daily tasks", "duration": "30 min", "link": "/tasks"}
        ),
        "latest_resume_score": latest_resume.score if latest_resume else None,
        "avg_interview_score": avg_interview_score,
        "interviews_taken": len(interviews),
        "projects_completed": projects_completed,
        "streak_days": compute_learning_streak(db, current_user.id),
        "weekly_progress": weekly_progress,
        "skill_distribution": [
            {"level": "Beginner", "count": sum(1 for s in skills if s.proficiency == "Beginner")},
            {"level": "Intermediate", "count": sum(1 for s in skills if s.proficiency == "Intermediate")},
            {"level": "Advanced", "count": sum(1 for s in skills if s.proficiency == "Advanced")},
        ],
        "recent_activities": [
            {
                "id": a.id,
                "activity_type": a.activity_type,
                "description": a.description,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in activities
        ],
        "recommendations": smart_tips[:4],
        "ai_configured": settings.ai_configured,
    }
