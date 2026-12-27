from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, Skill, StudentProfile, User, utcnow
from app.schemas import ProfileUpdateRequest, SkillCreateRequest, SkillUpdateRequest
from app.security import get_current_user
from app.services.career_data import ALL_CAREER_NAMES

router = APIRouter(prefix="/api/profile", tags=["Profile & Skills"])


def _clean_list(items: list[str] | None) -> list[str]:
    if items is None:
        return []
    seen = set()
    cleaned = []
    for item in items:
        val = str(item).strip()[:80]
        if val and val.lower() not in seen:
            seen.add(val.lower())
            cleaned.append(val)
    return cleaned[:40]


def _get_or_create_profile(db: Session, user_id: int) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def _sync_skills_from_profile(db: Session, user_id: int, tech_skills: list[str], langs: list[str], default_level: str) -> None:
    existing_map = {s.name.lower(): s for s in db.query(Skill).filter(Skill.user_id == user_id).all()}
    for name in tech_skills:
        if name.lower() not in existing_map:
            skill = Skill(
                user_id=user_id,
                name=name,
                category="Technical",
                proficiency=default_level,
                source="profile",
            )
            db.add(skill)
            existing_map[name.lower()] = skill
    for lang in langs:
        if lang.lower() not in existing_map:
            skill = Skill(
                user_id=user_id,
                name=lang,
                category="Programming",
                proficiency=default_level,
                source="profile",
            )
            db.add(skill)
            existing_map[lang.lower()] = skill


def serialize_profile(user: User, profile: StudentProfile, skills: list[Skill]) -> dict:
    filled_fields = sum(
        1
        for cond in [
            bool(profile.college_name),
            bool(profile.department),
            bool(profile.academic_year),
            bool(profile.technical_skills),
            bool(profile.programming_languages),
            bool(profile.interests),
            bool(profile.preferred_career),
            bool(profile.career_goals),
        ]
        if cond
    )
    return {
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
        },
        "college_name": profile.college_name,
        "department": profile.department,
        "academic_year": profile.academic_year,
        "technical_skills": profile.technical_skills or [],
        "programming_languages": profile.programming_languages or [],
        "interests": profile.interests or [],
        "preferred_career": profile.preferred_career,
        "knowledge_level": profile.knowledge_level,
        "career_goals": profile.career_goals,
        "daily_hours": profile.daily_hours,
        "weekly_goal_tasks": profile.weekly_goal_tasks,
        "completion_percentage": round((filled_fields / 8) * 100),
        "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
        "skills": [
            {
                "id": s.id,
                "name": s.name,
                "category": s.category,
                "proficiency": s.proficiency,
                "source": s.source,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in skills
        ],
        "career_options": ALL_CAREER_NAMES,
    }


@router.get("")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _get_or_create_profile(db, current_user.id)
    skills = db.query(Skill).filter(Skill.user_id == current_user.id).order_by(Skill.name.asc()).all()
    return serialize_profile(current_user, profile, skills)


@router.put("")
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_or_create_profile(db, current_user.id)

    if payload.full_name is not None:
        current_user.full_name = payload.full_name.strip()
    if payload.college_name is not None:
        profile.college_name = payload.college_name.strip()
    if payload.department is not None:
        profile.department = payload.department.strip()
    if payload.academic_year is not None:
        profile.academic_year = payload.academic_year.strip()
    if payload.technical_skills is not None:
        profile.technical_skills = _clean_list(payload.technical_skills)
    if payload.programming_languages is not None:
        profile.programming_languages = _clean_list(payload.programming_languages)
    if payload.interests is not None:
        profile.interests = _clean_list(payload.interests)
    if payload.preferred_career is not None:
        profile.preferred_career = payload.preferred_career.strip()
    if payload.knowledge_level is not None:
        profile.knowledge_level = payload.knowledge_level
    if payload.career_goals is not None:
        profile.career_goals = payload.career_goals.strip()
    if payload.daily_hours is not None:
        profile.daily_hours = payload.daily_hours
    if payload.weekly_goal_tasks is not None:
        profile.weekly_goal_tasks = payload.weekly_goal_tasks

    profile.updated_at = utcnow()
    _sync_skills_from_profile(
        db,
        current_user.id,
        profile.technical_skills or [],
        profile.programming_languages or [],
        profile.knowledge_level or "Beginner",
    )
    db.add(ActivityLog(user_id=current_user.id, activity_type="profile", description="Updated student profile and career preferences."))
    db.commit()
    db.refresh(profile)
    db.refresh(current_user)

    skills = db.query(Skill).filter(Skill.user_id == current_user.id).order_by(Skill.name.asc()).all()
    return serialize_profile(current_user, profile, skills)


@router.get("/skills")
def list_skills(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    skills = db.query(Skill).filter(Skill.user_id == current_user.id).order_by(Skill.name.asc()).all()
    return {
        "skills": [
            {
                "id": s.id,
                "name": s.name,
                "category": s.category,
                "proficiency": s.proficiency,
                "source": s.source,
            }
            for s in skills
        ]
    }


@router.post("/skills", status_code=status.HTTP_201_CREATED)
def add_skill(
    payload: SkillCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    name = payload.name.strip()
    existing = (
        db.query(Skill)
        .filter(Skill.user_id == current_user.id, Skill.name.ilike(name))
        .first()
    )
    if existing:
        existing.proficiency = payload.proficiency
        existing.category = payload.category
        existing.updated_at = utcnow()
        db.commit()
        db.refresh(existing)
        return {
            "id": existing.id,
            "name": existing.name,
            "category": existing.category,
            "proficiency": existing.proficiency,
            "source": existing.source,
        }

    skill = Skill(
        user_id=current_user.id,
        name=name,
        category=payload.category,
        proficiency=payload.proficiency,
        source="manual",
    )
    db.add(skill)

    # Also mirror into profile lists so career matching stays fresh
    profile = _get_or_create_profile(db, current_user.id)
    if payload.category == "Programming":
        langs = list(profile.programming_languages or [])
        if name.lower() not in [x.lower() for x in langs]:
            langs.append(name)
            profile.programming_languages = langs
    else:
        tech = list(profile.technical_skills or [])
        if name.lower() not in [x.lower() for x in tech]:
            tech.append(name)
            profile.technical_skills = tech

    db.add(ActivityLog(user_id=current_user.id, activity_type="skill", description=f"Added skill '{name}' ({payload.proficiency})."))
    db.commit()
    db.refresh(skill)
    return {
        "id": skill.id,
        "name": skill.name,
        "category": skill.category,
        "proficiency": skill.proficiency,
        "source": skill.source,
    }


@router.put("/skills/{skill_id}")
def update_skill(
    skill_id: int,
    payload: SkillUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skill = db.query(Skill).filter(Skill.id == skill_id, Skill.user_id == current_user.id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found.")
    if payload.category is not None:
        skill.category = payload.category
    if payload.proficiency is not None:
        skill.proficiency = payload.proficiency
    skill.updated_at = utcnow()
    db.commit()
    db.refresh(skill)
    return {
        "id": skill.id,
        "name": skill.name,
        "category": skill.category,
        "proficiency": skill.proficiency,
        "source": skill.source,
    }


@router.delete("/skills/{skill_id}")
def delete_skill(
    skill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    skill = db.query(Skill).filter(Skill.id == skill_id, Skill.user_id == current_user.id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found.")
    db.delete(skill)
    db.commit()
    return {"message": "Skill removed."}
