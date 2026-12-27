from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ActivityLog, ChatMessage, StudentProfile, User
from app.schemas import ChatSendRequest
from app.security import get_current_user
from app.services.ai_service import chat_with_mentor

router = APIRouter(prefix="/api/chat", tags=["AI Career Mentor"])


def _serialize_msg(m: ChatMessage) -> dict:
    return {
        "id": m.id,
        "session_id": m.session_id,
        "role": m.role,
        "language": m.language,
        "content": m.content,
        "is_demo_mode": m.is_demo_mode,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


@router.get("/history")
def get_chat_history(
    session_id: str = Query(default="default", max_length=64),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id, ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
        .all()
    )
    return {"messages": [_serialize_msg(m) for m in msgs], "session_id": session_id}


@router.post("/send")
def send_chat_message(
    payload: ChatSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    profile_data = {
        "preferred_career": profile.preferred_career if profile else "",
        "knowledge_level": profile.knowledge_level if profile else "Beginner",
        "technical_skills": (profile.technical_skills or []) if profile else [],
        "programming_languages": (profile.programming_languages or []) if profile else [],
        "department": profile.department if profile else "",
        "academic_year": profile.academic_year if profile else "",
    }

    recent_rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id, ChatMessage.session_id == payload.session_id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
        .limit(8)
        .all()
    )
    recent_history = [{"role": m.role, "content": m.content} for m in reversed(recent_rows)]

    user_msg = ChatMessage(
        user_id=current_user.id,
        session_id=payload.session_id,
        role="user",
        language=payload.language if payload.language in ("en", "ta") else "en",
        content=payload.message.strip(),
        is_demo_mode=False,
    )
    db.add(user_msg)
    db.flush()

    ai_result = chat_with_mentor(
        message=payload.message.strip(),
        language_pref=payload.language,
        profile_data=profile_data,
        history=recent_history,
    )
    user_msg.language = ai_result["language"]

    bot_msg = ChatMessage(
        user_id=current_user.id,
        session_id=payload.session_id,
        role="assistant",
        language=ai_result["language"],
        content=ai_result["reply"],
        is_demo_mode=ai_result["is_demo_mode"],
    )
    db.add(bot_msg)
    db.add(ActivityLog(user_id=current_user.id, activity_type="chat", description="Asked the AI Career Mentor a question."))
    db.commit()
    db.refresh(user_msg)
    db.refresh(bot_msg)

    return {
        "user_message": _serialize_msg(user_msg),
        "assistant_message": _serialize_msg(bot_msg),
        "is_demo_mode": ai_result["is_demo_mode"],
        "notice": ai_result["notice"],
    }


@router.delete("/history")
def clear_chat_history(
    session_id: str = Query(default="default", max_length=64),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(ChatMessage).filter(
        ChatMessage.user_id == current_user.id,
        ChatMessage.session_id == session_id,
    ).delete()
    db.commit()
    return {"message": "Conversation cleared."}
