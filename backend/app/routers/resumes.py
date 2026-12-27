from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, Resume, Skill, StudentProfile, User
from app.schemas import ResumeJDCompareRequest
from app.security import get_current_user
from app.services.ai_service import analyze_resume_text, compare_resume_with_jd
from app.services.resume_service import save_and_extract_pdf

router = APIRouter(prefix="/api/resumes", tags=["Resume Analyzer"])


def _serialize_resume(r: Resume, include_text: bool = False) -> dict:
    data = {
        "id": r.id,
        "filename": r.filename,
        "file_size": r.file_size,
        "page_count": r.page_count,
        "score": r.score,
        "analysis": r.analysis_json or {},
        "jd_comparison": r.jd_comparison_json,
        "is_demo_mode": r.is_demo_mode,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }
    if include_text:
        data["extracted_text"] = r.extracted_text
    return data


@router.get("")
def list_resumes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    return {"resumes": [_serialize_resume(r) for r in resumes]}


@router.get("/{resume_id}")
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    return _serialize_resume(resume, include_text=True)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_and_analyze_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    extracted = await save_and_extract_pdf(file, current_user.id)
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    target_career = profile.preferred_career if profile else ""

    ai_result = analyze_resume_text(extracted["extracted_text"], target_career=target_career)

    resume = Resume(
        user_id=current_user.id,
        filename=extracted["filename"],
        stored_path=extracted["stored_path"],
        file_size=extracted["file_size"],
        page_count=extracted["page_count"],
        extracted_text=extracted["extracted_text"],
        score=ai_result["score"],
        analysis_json=ai_result["analysis"],
        is_demo_mode=ai_result["is_demo_mode"],
    )
    db.add(resume)

    # Record genuinely extracted resume skills into Skills table (marked source="resume")
    existing_names = {s.name.lower() for s in db.query(Skill).filter(Skill.user_id == current_user.id).all()}
    for skill_name in ai_result["analysis"].get("technical_skills", [])[:20]:
        if skill_name.lower() not in existing_names:
            db.add(
                Skill(
                    user_id=current_user.id,
                    name=skill_name,
                    category="Technical",
                    proficiency=profile.knowledge_level if profile else "Beginner",
                    source="resume",
                )
            )
            existing_names.add(skill_name.lower())

    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="resume",
            description=f"Analyzed resume '{extracted['filename']}' (Score: {ai_result['score']}/100).",
        )
    )
    db.commit()
    db.refresh(resume)

    payload = _serialize_resume(resume, include_text=True)
    payload["notice"] = ai_result["notice"]
    return payload


@router.post("/{resume_id}/compare-jd")
def compare_jd(
    resume_id: int,
    payload: ResumeJDCompareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    result = compare_resume_with_jd(resume.extracted_text, payload.job_description)
    resume.jd_comparison_json = result["comparison"]
    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="resume",
            description=f"Compared resume '{resume.filename}' against a job description ({result['comparison']['match_percentage']}% match).",
        )
    )
    db.commit()
    db.refresh(resume)
    return {
        "resume_id": resume.id,
        "jd_comparison": result["comparison"],
        "is_demo_mode": result["is_demo_mode"],
        "notice": result["notice"],
    }


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")
    try:
        path = Path(resume.stored_path)
        if path.exists():
            path.unlink(missing_ok=True)
    except OSError:
        pass
    db.delete(resume)
    db.commit()
    return {"message": "Resume deleted."}
