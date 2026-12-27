from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, InterviewAnswer, MockInterview, StudentProfile, User, utcnow
from app.schemas import InterviewAnswerSubmitRequest, InterviewStartRequest
from app.security import get_current_user
from app.services.ai_service import evaluate_interview_answer, generate_interview_questions

router = APIRouter(prefix="/api/interviews", tags=["Mock Interviews"])


def _serialize_interview(iv: MockInterview) -> dict:
    answers = iv.answers or []
    answered_count = sum(1 for a in answers if a.user_answer)
    return {
        "id": iv.id,
        "career_role": iv.career_role,
        "category": iv.category,
        "difficulty": iv.difficulty,
        "status": iv.status,
        "average_score": iv.average_score,
        "question_count": len(answers),
        "answered_count": answered_count,
        "is_demo_mode": iv.is_demo_mode,
        "created_at": iv.created_at.isoformat() if iv.created_at else None,
        "completed_at": iv.completed_at.isoformat() if iv.completed_at else None,
        "answers": [
            {
                "id": a.id,
                "order_index": a.order_index,
                "question": a.question,
                "question_type": a.question_type,
                "user_answer": a.user_answer,
                "score": a.score,
                "feedback": a.feedback,
                "strengths": a.strengths or [],
                "weaknesses": a.weaknesses or [],
                "improvements": a.improvements or [],
                "sample_answer": a.sample_answer,
                "answered_at": a.answered_at.isoformat() if a.answered_at else None,
            }
            for a in answers
        ],
    }


@router.get("")
def list_interviews(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    interviews = (
        db.query(MockInterview)
        .filter(MockInterview.user_id == current_user.id)
        .order_by(MockInterview.created_at.desc())
        .all()
    )
    return {"interviews": [_serialize_interview(iv) for iv in interviews]}


@router.get("/{interview_id}")
def get_interview(
    interview_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    iv = (
        db.query(MockInterview)
        .filter(MockInterview.id == interview_id, MockInterview.user_id == current_user.id)
        .first()
    )
    if not iv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview session not found.")
    return _serialize_interview(iv)


@router.post("/start", status_code=status.HTTP_201_CREATED)
def start_interview(
    payload: InterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    role = (payload.career_role or (profile.preferred_career if profile else "") or "Software Developer").strip()

    result = generate_interview_questions(role, payload.category, payload.difficulty, payload.question_count)

    iv = MockInterview(
        user_id=current_user.id,
        career_role=role,
        category=payload.category,
        difficulty=payload.difficulty,
        status="active",
        average_score=0.0,
        is_demo_mode=result["is_demo_mode"],
    )
    db.add(iv)
    db.flush()

    for idx, q in enumerate(result["questions"], start=1):
        db.add(
            InterviewAnswer(
                interview_id=iv.id,
                order_index=idx,
                question=q["question"],
                question_type=q["question_type"],
            )
        )

    db.add(
        ActivityLog(
            user_id=current_user.id,
            activity_type="interview",
            description=f"Started {payload.category} mock interview for {role}.",
        )
    )
    db.commit()
    db.refresh(iv)

    data = _serialize_interview(iv)
    data["notice"] = result["notice"]
    return data


@router.post("/{interview_id}/answers/{answer_id}")
def submit_answer(
    interview_id: int,
    answer_id: int,
    payload: InterviewAnswerSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    iv = (
        db.query(MockInterview)
        .filter(MockInterview.id == interview_id, MockInterview.user_id == current_user.id)
        .first()
    )
    if not iv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview session not found.")

    ans = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.id == answer_id, InterviewAnswer.interview_id == iv.id)
        .first()
    )
    if not ans:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interview question not found.")

    eval_result = evaluate_interview_answer(iv.career_role, ans.question, ans.question_type, payload.answer)

    ans.user_answer = payload.answer.strip()
    ans.score = eval_result["score"]
    ans.feedback = eval_result["feedback"]
    ans.strengths = eval_result["strengths"]
    ans.weaknesses = eval_result["weaknesses"]
    ans.improvements = eval_result["improvements"]
    ans.sample_answer = eval_result["sample_answer"]
    ans.answered_at = utcnow()
    db.flush()

    all_answers = db.query(InterviewAnswer).filter(InterviewAnswer.interview_id == iv.id).all()
    scored = [a.score for a in all_answers if a.score is not None]
    iv.average_score = round(sum(scored) / len(scored), 1) if scored else 0.0
    if len(scored) == len(all_answers) and all_answers:
        iv.status = "completed"
        iv.completed_at = utcnow()
        db.add(
            ActivityLog(
                user_id=current_user.id,
                activity_type="interview",
                description=f"Completed {iv.category} mock interview (Avg score: {iv.average_score}/100).",
            )
        )

    db.commit()
    db.refresh(iv)
    data = _serialize_interview(iv)
    data["notice"] = eval_result["notice"]
    return data
