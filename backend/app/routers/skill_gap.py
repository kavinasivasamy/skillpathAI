from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Skill, StudentProfile, User
from app.security import get_current_user
from app.services.ai_service import generate_skill_gap_recommendations
from app.services.career_data import ALL_CAREER_NAMES, get_career_entry, skills_match

router = APIRouter(prefix="/api/skill-gap", tags=["Skill Gap Analysis"])


@router.get("")
def get_skill_gap_analysis(
    career: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    chosen_career = (career or (profile.preferred_career if profile else "") or "Full Stack Developer").strip()
    canonical_name, info = get_career_entry(chosen_career)
    required_skills = info["required_skills"]

    skill_rows = db.query(Skill).filter(Skill.user_id == current_user.id).all()
    skill_map: dict[str, str] = {}
    for s in skill_rows:
        skill_map[s.name] = s.proficiency
    if profile:
        default_lvl = profile.knowledge_level or "Beginner"
        for s in (profile.technical_skills or []) + (profile.programming_languages or []):
            if s not in skill_map:
                skill_map[s] = default_lvl

    all_user_skills = list(skill_map.keys())
    existing_matched = []
    missing_skills = []

    for req in required_skills:
        matched_user_skill = next((us for us in all_user_skills if skills_match(us, req)), None)
        if matched_user_skill:
            existing_matched.append({
                "skill": req,
                "matched_as": matched_user_skill,
                "proficiency": skill_map.get(matched_user_skill, "Beginner"),
            })
        else:
            missing_skills.append(req)

    beginner_skills = [name for name, lvl in skill_map.items() if lvl == "Beginner"]
    intermediate_skills = [name for name, lvl in skill_map.items() if lvl == "Intermediate"]
    advanced_skills = [name for name, lvl in skill_map.items() if lvl == "Advanced"]

    readiness_score = round((len(existing_matched) / max(len(required_skills), 1)) * 100, 1)

    weak_required = [item["skill"] for item in existing_matched if item["proficiency"] == "Beginner"]
    ai_advice = generate_skill_gap_recommendations(
        career_goal=canonical_name,
        existing=[x["skill"] for x in existing_matched],
        missing=missing_skills,
        weak=weak_required,
    )

    chart_data = [
        {"name": "Existing Matched", "value": len(existing_matched)},
        {"name": "Missing", "value": len(missing_skills)},
    ]
    proficiency_breakdown = [
        {"level": "Beginner", "count": len(beginner_skills)},
        {"level": "Intermediate", "count": len(intermediate_skills)},
        {"level": "Advanced", "count": len(advanced_skills)},
    ]

    return {
        "career_goal": canonical_name,
        "available_careers": ALL_CAREER_NAMES,
        "readiness_score": readiness_score,
        "total_required": len(required_skills),
        "existing_skills": existing_matched,
        "missing_skills": missing_skills,
        "priority_skills": missing_skills[:5] + weak_required[:2],
        "beginner_skills": beginner_skills,
        "intermediate_skills": intermediate_skills,
        "advanced_skills": advanced_skills,
        "chart_data": chart_data,
        "proficiency_breakdown": proficiency_breakdown,
        "summary": ai_advice["summary"],
        "recommendations": ai_advice["recommendations"],
        "is_demo_mode": ai_advice["is_demo_mode"],
        "notice": ai_advice["notice"],
    }
