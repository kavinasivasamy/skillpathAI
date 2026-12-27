from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ActivityLog,
    ChatMessage,
    LearningRoadmap,
    MockInterview,
    Resume,
    StudentProfile,
    User,
    utcnow,
)
from app.schemas import AdminUserUpdateRequest
from app.security import require_admin

router = APIRouter(prefix="/api/admin", tags=["Admin Panel"])


@router.get("/stats")
def get_admin_stats(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_students = db.query(User).filter(User.role == "student").count()
    active_accounts = db.query(User).filter(User.is_active == True).count()  # noqa: E712
    week_ago = utcnow() - timedelta(days=7)
    recent_active = db.query(User).filter(User.last_login_at != None, User.last_login_at >= week_ago).count()  # noqa: E712

    total_roadmaps = db.query(LearningRoadmap).count()
    total_resumes = db.query(Resume).count()
    total_interviews = db.query(MockInterview).count()
    total_chats = db.query(ChatMessage).filter(ChatMessage.role == "user").count()

    # Popular career goals breakdown
    career_rows = (
        db.query(StudentProfile.preferred_career, func.count(StudentProfile.id))
        .filter(StudentProfile.preferred_career != "")
        .group_by(StudentProfile.preferred_career)
        .order_by(func.count(StudentProfile.id).desc())
        .limit(8)
        .all()
    )
    popular_careers = [{"career": c, "students": cnt} for c, cnt in career_rows]

    usage_chart = [
        {"feature": "Roadmaps", "count": total_roadmaps},
        {"feature": "Resumes", "count": total_resumes},
        {"feature": "Interviews", "count": total_interviews},
        {"feature": "Chat Prompts", "count": total_chats},
    ]

    recent_logs = (
        db.query(ActivityLog, User.full_name)
        .join(User, User.id == ActivityLog.user_id)
        .order_by(ActivityLog.created_at.desc())
        .limit(12)
        .all()
    )

    return {
        "total_users": total_users,
        "total_students": total_students,
        "active_accounts": active_accounts,
        "active_last_7_days": recent_active,
        "total_roadmaps": total_roadmaps,
        "total_resumes": total_resumes,
        "total_interviews": total_interviews,
        "total_chat_messages": total_chats,
        "popular_careers": popular_careers,
        "usage_chart": usage_chart,
        "recent_activity": [
            {
                "id": log.id,
                "user_name": name,
                "activity_type": log.activity_type,
                "description": log.description,
                "created_at": log.created_at.isoformat() if log.created_at else None,
            }
            for log, name in recent_logs
        ],
    }


@router.get("/users")
def list_users(_admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.created_at.desc()).all()
    profiles = {p.user_id: p for p in db.query(StudentProfile).all()}
    return {
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "college_name": profiles[u.id].college_name if u.id in profiles else "",
                "department": profiles[u.id].department if u.id in profiles else "",
                "preferred_career": profiles[u.id].preferred_career if u.id in profiles else "",
                "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
                "created_at": u.created_at.isoformat() if u.created_at else None,
            }
            for u in users
        ]
    }


@router.patch("/users/{user_id}")
def update_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    if user.id == admin.id and payload.is_active is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot deactivate your own admin account.")
    if user.id == admin.id and payload.role == "student":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot remove your own admin role.")

    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.role is not None:
        user.role = payload.role
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
    }
