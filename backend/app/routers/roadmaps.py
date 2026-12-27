from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ActivityLog,
    LearningProgress,
    LearningRoadmap,
    RoadmapTopic,
    Skill,
    StudentProfile,
    User,
    utcnow,
)
from app.schemas import RoadmapGenerateRequest, TopicProgressUpdateRequest
from app.security import get_current_user
from app.services.ai_service import generate_roadmap
from app.services.career_data import get_career_entry, skills_match

router = APIRouter(prefix="/api/roadmaps", tags=["Learning Roadmaps"])


def _serialize_roadmap(rm: LearningRoadmap) -> dict:
    topics = rm.topics or []
    total = len(topics)
    completed = sum(1 for t in topics if t.is_completed)
    pct = round((completed / total) * 100, 1) if total else 0.0
    return {
        "id": rm.id,
        "career_goal": rm.career_goal,
        "title": rm.title,
        "summary": rm.summary,
        "knowledge_level": rm.knowledge_level,
        "available_hours_per_week": rm.available_hours_per_week,
        "estimated_weeks": rm.estimated_weeks,
        "is_active": rm.is_active,
        "is_demo_mode": rm.is_demo_mode,
        "total_topics": total,
        "completed_topics": completed,
        "completion_percentage": pct,
        "created_at": rm.created_at.isoformat() if rm.created_at else None,
        "topics": [
            {
                "id": t.id,
                "order_index": t.order_index,
                "title": t.title,
                "description": t.description,
                "objectives": t.objectives or [],
                "estimated_duration": t.estimated_duration,
                "difficulty": t.difficulty,
                "resources": t.resources or [],
                "exercises": t.exercises or [],
                "mini_projects": t.mini_projects or [],
                "is_completed": t.is_completed,
                "completed_at": t.completed_at.isoformat() if t.completed_at else None,
            }
            for t in topics
        ],
    }


@router.get("")
def list_roadmaps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    roadmaps = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.is_active.desc(), LearningRoadmap.created_at.desc())
        .all()
    )
    return {"roadmaps": [_serialize_roadmap(rm) for rm in roadmaps]}


@router.get("/{roadmap_id}")
def get_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")
    return _serialize_roadmap(rm)


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def create_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    career_goal = (payload.career_goal or (profile.preferred_career if profile else "") or "Full Stack Developer").strip()
    knowledge_level = payload.knowledge_level or (profile.knowledge_level if profile else "Beginner")

    user_skills_rows = db.query(Skill).filter(Skill.user_id == current_user.id).all()
    existing_skills = list(
        set(
            [s.name for s in user_skills_rows]
            + ((profile.technical_skills or []) if profile else [])
            + ((profile.programming_languages or []) if profile else [])
        )
    )

    _, info = get_career_entry(career_goal)
    missing_skills = [req for req in info["required_skills"] if not any(skills_match(us, req) for us in existing_skills)]

    ai_result = generate_roadmap(
        career_goal=career_goal,
        existing_skills=existing_skills,
        missing_skills=missing_skills,
        knowledge_level=knowledge_level,
        available_hours_per_week=payload.available_hours_per_week,
    )

    # Mark previous active roadmaps inactive so the new one is primary
    db.query(LearningRoadmap).filter(
        LearningRoadmap.user_id == current_user.id,
        LearningRoadmap.is_active == True,  # noqa: E712
    ).update({"is_active": False})

    # Sync preferred career
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
    profile.preferred_career = career_goal

    roadmap = LearningRoadmap(
        user_id=current_user.id,
        career_goal=career_goal,
        title=ai_result["title"],
        summary=ai_result["summary"],
        knowledge_level=knowledge_level,
        available_hours_per_week=payload.available_hours_per_week,
        estimated_weeks=ai_result["estimated_weeks"],
        is_active=True,
        is_demo_mode=ai_result["is_demo_mode"],
    )
    db.add(roadmap)
    db.flush()

    for t in ai_result["topics"]:
        db.add(
            RoadmapTopic(
                roadmap_id=roadmap.id,
                order_index=t["order_index"],
                title=t["title"],
                description=t["description"],
                objectives=t["objectives"],
                estimated_duration=t["estimated_duration"],
                difficulty=t["difficulty"],
                resources=t["resources"],
                exercises=t["exercises"],
                mini_projects=t["mini_projects"],
                is_completed=False,
            )
        )

    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="roadmap",
            description=f"Generated personalized roadmap for {career_goal} ({len(ai_result['topics'])} topics).",
        )
    )
    db.commit()
    db.refresh(roadmap)

    data = _serialize_roadmap(roadmap)
    data["notice"] = ai_result["notice"]
    return data


@router.post("/{roadmap_id}/activate")
def activate_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")

    db.query(LearningRoadmap).filter(LearningRoadmap.user_id == current_user.id).update({"is_active": False})
    rm.is_active = True
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if profile:
        profile.preferred_career = rm.career_goal
    db.commit()
    db.refresh(rm)
    return _serialize_roadmap(rm)


@router.patch("/{roadmap_id}/topics/{topic_id}")
def update_topic_progress(
    roadmap_id: int,
    topic_id: int,
    payload: TopicProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")

    topic = db.query(RoadmapTopic).filter(RoadmapTopic.id == topic_id, RoadmapTopic.roadmap_id == rm.id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")

    topic.is_completed = payload.is_completed
    topic.completed_at = utcnow() if payload.is_completed else None
    rm.updated_at = utcnow()

    if payload.is_completed:
        db.add(
            LearningProgress(
                user_id=current_user.id,
                roadmap_id=rm.id,
                topic_id=topic.id,
                status="completed",
                time_spent_minutes=payload.time_spent_minutes,
                notes=payload.notes,
                recorded_date=date.today(),
            )
        )
        db.add(
            ActivityLog(
                user_id=current_user.id,
                activity_type="roadmap",
                description=f"Completed topic: {topic.title}.",
            )
        )
    else:
        db.add(
            ActivityLog(
                user_id=current_user.id,
                activity_type="roadmap",
                description=f"Marked topic pending: {topic.title}.",
            )
        )

    db.commit()
    db.refresh(rm)
    return _serialize_roadmap(rm)


@router.delete("/{roadmap_id}")
def delete_roadmap(
    roadmap_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap not found.")
    db.delete(rm)
    db.commit()
    return {"message": "Roadmap deleted."}
