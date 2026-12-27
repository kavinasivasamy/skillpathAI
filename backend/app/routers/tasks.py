from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ActivityLog,
    DailyTask,
    LearningRoadmap,
    Skill,
    StudentProfile,
    User,
    utcnow,
)
from app.schemas import DailyTaskCreateRequest, DailyTaskGenerateRequest, DailyTaskUpdateRequest
from app.security import get_current_user
from app.services.ai_service import generate_daily_tasks
from app.services.career_data import get_career_entry, skills_match

router = APIRouter(prefix="/api/tasks", tags=["Daily Learning Tasks"])


def _serialize_task(t: DailyTask) -> dict:
    return {
        "id": t.id,
        "title": t.title,
        "description": t.description,
        "category": t.category,
        "estimated_minutes": t.estimated_minutes,
        "task_date": t.task_date.isoformat() if t.task_date else None,
        "is_completed": t.is_completed,
        "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        "source": t.source,
        "is_demo_mode": t.is_demo_mode,
    }


def compute_learning_streak(db: Session, user_id: int) -> int:
    completed_dates = {
        row[0]
        for row in db.query(DailyTask.task_date)
        .filter(DailyTask.user_id == user_id, DailyTask.is_completed == True)  # noqa: E712
        .distinct()
        .all()
    }
    if not completed_dates:
        return 0
    today = date.today()
    cursor = today if today in completed_dates else (today - timedelta(days=1))
    streak = 0
    while cursor in completed_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


@router.get("")
def get_tasks_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    week_start = today - timedelta(days=6)

    all_tasks = (
        db.query(DailyTask)
        .filter(DailyTask.user_id == current_user.id)
        .order_by(DailyTask.task_date.desc(), DailyTask.is_completed.asc(), DailyTask.id.desc())
        .all()
    )

    today_tasks = [t for t in all_tasks if t.task_date == today]
    today_completed = sum(1 for t in today_tasks if t.is_completed)
    week_tasks = [t for t in all_tasks if t.task_date and t.task_date >= week_start]
    week_completed = sum(1 for t in week_tasks if t.is_completed)

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    weekly_goal = profile.weekly_goal_tasks if profile else 10

    history = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        day_rows = [t for t in all_tasks if t.task_date == d]
        history.append({
            "date": d.isoformat(),
            "label": d.strftime("%a"),
            "completed": sum(1 for t in day_rows if t.is_completed),
            "total": len(day_rows),
        })

    return {
        "today": today.isoformat(),
        "today_tasks": [_serialize_task(t) for t in today_tasks],
        "today_completed": today_completed,
        "today_total": len(today_tasks),
        "today_percentage": round((today_completed / len(today_tasks)) * 100, 1) if today_tasks else 0.0,
        "week_completed": week_completed,
        "weekly_goal": weekly_goal,
        "weekly_goal_percentage": round(min(100.0, (week_completed / max(weekly_goal, 1)) * 100), 1),
        "streak_days": compute_learning_streak(db, current_user.id),
        "history": history,
        "recent_tasks": [_serialize_task(t) for t in all_tasks[:25]],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_task(
    payload: DailyTaskCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = DailyTask(
        user_id=current_user.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        category=payload.category,
        estimated_minutes=payload.estimated_minutes,
        task_date=payload.task_date or date.today(),
        source="manual",
        is_demo_mode=False,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return _serialize_task(task)


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def generate_tasks(
    payload: DailyTaskGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    career_goal = (profile.preferred_career if profile else "") or "Full Stack Developer"

    active_rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id, LearningRoadmap.is_active == True)  # noqa: E712
        .first()
    )
    pending_topics = [t.title for t in (active_rm.topics or []) if not t.is_completed] if active_rm else []

    user_skills = [s.name for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()]
    _, info = get_career_entry(career_goal)
    missing_skills = [req for req in info["required_skills"] if not any(skills_match(us, req) for us in user_skills)]

    ai_result = generate_daily_tasks(
        career_goal=career_goal,
        pending_topics=pending_topics,
        missing_skills=missing_skills,
        count=payload.count,
        focus_area=payload.focus_area,
    )

    today = date.today()
    created = []
    for t in ai_result["tasks"]:
        task = DailyTask(
            user_id=current_user.id,
            title=t["title"],
            description=t["description"],
            category=t["category"],
            estimated_minutes=t["estimated_minutes"],
            task_date=today,
            source="ai",
            is_demo_mode=ai_result["is_demo_mode"],
        )
        db.add(task)
        created.append(task)

    db.add(ActivityLog(user_id=current_user.id, activity_type="task", description=f"Generated {len(created)} daily learning tasks."))
    db.commit()
    for t in created:
        db.refresh(t)

    return {
        "tasks": [_serialize_task(t) for t in created],
        "is_demo_mode": ai_result["is_demo_mode"],
        "notice": ai_result["notice"],
    }


@router.patch("/{task_id}")
def update_task(
    task_id: int,
    payload: DailyTaskUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(DailyTask).filter(DailyTask.id == task_id, DailyTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")

    if payload.title is not None:
        task.title = payload.title.strip()
    if payload.description is not None:
        task.description = payload.description.strip()
    if payload.is_completed is not None:
        task.is_completed = payload.is_completed
        task.completed_at = utcnow() if payload.is_completed else None
        if payload.is_completed:
            db.add(ActivityLog(user_id=current_user.id, activity_type="task", description=f"Completed daily task: {task.title}."))

    db.commit()
    db.refresh(task)
    return _serialize_task(task)


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(DailyTask).filter(DailyTask.id == task_id, DailyTask.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    db.delete(task)
    db.commit()
    return {"message": "Task deleted."}
