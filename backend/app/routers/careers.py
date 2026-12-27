from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, CareerRecommendation, StudentProfile, User
from app.schemas import CareerRecommendRequest, CareerSelectRequest
from app.security import get_current_user
from app.services.ai_service import recommend_careers

router = APIRouter(prefix="/api/careers", tags=["Career Recommendations"])


def _serialize_rec(rec: CareerRecommendation) -> dict:
    return {
        "id": rec.id,
        "career_title": rec.career_title,
        "match_score": rec.match_score,
        "description": rec.description,
        "reason": rec.reason,
        "required_skills": rec.required_skills or [],
        "programming_languages": rec.programming_languages or [],
        "tools_technologies": rec.tools_technologies or [],
        "suggested_projects": rec.suggested_projects or [],
        "learning_resources": rec.learning_resources or [],
        "possible_roles": rec.possible_roles or [],
        "is_selected": rec.is_selected,
        "is_demo_mode": rec.is_demo_mode,
        "created_at": rec.created_at.isoformat() if rec.created_at else None,
    }


@router.get("")
def list_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recs = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.match_score.desc(), CareerRecommendation.created_at.desc())
        .all()
    )
    return {
        "recommendations": [_serialize_rec(r) for r in recs],
        "disclaimer": "Career recommendations are AI-assisted exploratory suggestions based on your profile and are not guaranteed career outcomes.",
    }


@router.post("/recommend")
def generate_recommendations(
    payload: CareerRecommendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    profile_data = {
        "department": profile.department if profile else "",
        "academic_year": profile.academic_year if profile else "",
        "technical_skills": (profile.technical_skills or []) if profile else [],
        "programming_languages": (profile.programming_languages or []) if profile else [],
        "interests": (profile.interests or []) if profile else [],
        "preferred_career": profile.preferred_career if profile else "",
        "knowledge_level": profile.knowledge_level if profile else "Beginner",
        "career_goals": profile.career_goals if profile else "",
    }

    result = recommend_careers(profile_data, payload.additional_context)

    # Clear old recommendations for this student and store fresh personalized ones
    db.query(CareerRecommendation).filter(CareerRecommendation.user_id == current_user.id).delete()
    saved = []
    for item in result["recommendations"]:
        rec = CareerRecommendation(
            user_id=current_user.id,
            career_title=item["career_title"],
            match_score=item["match_score"],
            description=item["description"],
            reason=item["reason"],
            required_skills=item["required_skills"],
            programming_languages=item["programming_languages"],
            tools_technologies=item["tools_technologies"],
            suggested_projects=item["suggested_projects"],
            learning_resources=item["learning_resources"],
            possible_roles=item["possible_roles"],
            is_selected=(
                bool(profile_data["preferred_career"])
                and profile_data["preferred_career"].lower() == item["career_title"].lower()
            ),
            is_demo_mode=result["is_demo_mode"],
        )
        db.add(rec)
        saved.append(rec)

    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="career",
            description=f"Generated {len(saved)} career recommendations.",
        )
    )
    db.commit()
    for r in saved:
        db.refresh(r)

    return {
        "recommendations": [_serialize_rec(r) for r in saved],
        "is_demo_mode": result["is_demo_mode"],
        "notice": result["notice"],
        "disclaimer": "Career recommendations are AI-assisted exploratory suggestions based on your profile and are not guaranteed career outcomes.",
    }


@router.post("/select")
def select_career(
    payload: CareerSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    title = payload.career_title.strip()
    if not title:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Career title is required.")

    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
    profile.preferred_career = title

    recs = db.query(CareerRecommendation).filter(CareerRecommendation.user_id == current_user.id).all()
    for r in recs:
        r.is_selected = r.career_title.lower() == title.lower()

    db.add(ActivityLog(user_id=current_user.id, activity_type="career", description=f"Selected target career: {title}."))
    db.commit()
    return {"message": f"Target career updated to {title}.", "preferred_career": title}
