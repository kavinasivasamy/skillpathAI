from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, ProjectRecommendation, Skill, StudentProfile, User
from app.schemas import ProjectGenerateRequest, ProjectStatusUpdateRequest
from app.security import get_current_user
from app.services.ai_service import recommend_projects

router = APIRouter(prefix="/api/projects", tags=["Project Recommendations"])


def _serialize_project(p: ProjectRecommendation) -> dict:
    return {
        "id": p.id,
        "career_goal": p.career_goal,
        "title": p.title,
        "problem_statement": p.problem_statement,
        "description": p.description,
        "technologies": p.technologies or [],
        "difficulty": p.difficulty,
        "expected_outcome": p.expected_outcome,
        "skills_gained": p.skills_gained or [],
        "status": p.status,
        "is_demo_mode": p.is_demo_mode,
        "created_at": p.created_at.isoformat() if p.created_at else None,
    }


@router.get("")
def list_projects(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = (
        db.query(ProjectRecommendation)
        .filter(ProjectRecommendation.user_id == current_user.id)
        .order_by(ProjectRecommendation.created_at.desc())
        .all()
    )
    return {"projects": [_serialize_project(p) for p in projects]}


@router.post("/recommend", status_code=status.HTTP_201_CREATED)
def generate_projects(
    payload: ProjectGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    career_goal = (payload.career_goal or (profile.preferred_career if profile else "") or "Full Stack Developer").strip()

    skill_rows = db.query(Skill).filter(Skill.user_id == current_user.id).all()
    user_skills = list(
        set(
            [s.name for s in skill_rows]
            + ((profile.technical_skills or []) if profile else [])
            + ((profile.programming_languages or []) if profile else [])
        )
    )

    result = recommend_projects(career_goal, user_skills, payload.difficulty_focus)

    # Preserve projects already started or completed; replace old "suggested" batch
    db.query(ProjectRecommendation).filter(
        ProjectRecommendation.user_id == current_user.id,
        ProjectRecommendation.status == "suggested",
    ).delete()

    saved = []
    for item in result["projects"]:
        proj = ProjectRecommendation(
            user_id=current_user.id,
            career_goal=career_goal,
            title=item["title"],
            problem_statement=item["problem_statement"],
            description=item["description"],
            technologies=item["technologies"],
            difficulty=item["difficulty"],
            expected_outcome=item["expected_outcome"],
            skills_gained=item["skills_gained"],
            status="suggested",
            is_demo_mode=result["is_demo_mode"],
        )
        db.add(proj)
        saved.append(proj)

    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="project",
            description=f"Generated {len(saved)} project ideas for {career_goal}.",
        )
    )
    db.commit()
    for p in saved:
        db.refresh(p)

    return {
        "projects": [_serialize_project(p) for p in saved],
        "is_demo_mode": result["is_demo_mode"],
        "notice": result["notice"],
    }


@router.patch("/{project_id}/status")
def update_project_status(
    project_id: int,
    payload: ProjectStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = (
        db.query(ProjectRecommendation)
        .filter(ProjectRecommendation.id == project_id, ProjectRecommendation.user_id == current_user.id)
        .first()
    )
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    proj.status = payload.status
    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="project",
            description=f"Updated project '{proj.title}' status to {payload.status.replace('_', ' ')}.",
        )
    )
    db.commit()
    db.refresh(proj)
    return _serialize_project(proj)


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = (
        db.query(ProjectRecommendation)
        .filter(ProjectRecommendation.id == project_id, ProjectRecommendation.user_id == current_user.id)
        .first()
    )
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    db.delete(proj)
    db.commit()
    return {"message": "Project removed."}
