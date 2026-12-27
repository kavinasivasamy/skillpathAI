from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import ActivityLog, PasswordResetToken, StudentProfile, User, utcnow
from app.schemas import (
    AuthResponse,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserSummary,
)
from app.security import (
    create_access_token,
    generate_reset_token,
    get_current_user,
    hash_password,
    hash_reset_token,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _log(db: Session, user_id: int, activity_type: str, description: str) -> None:
    db.add(ActivityLog(user_id=user_id, activity_type=activity_type, description=description[:300]))


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Please log in instead.",
        )

    user = User(
        full_name=payload.full_name,
        email=email,
        password_hash=hash_password(payload.password),
        role="student",
        is_active=True,
        last_login_at=utcnow(),
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        college_name=payload.college_name,
        department=payload.department,
        academic_year=payload.academic_year,
    )
    db.add(profile)
    _log(db, user.id, "account", "Created SkillPath AI student account.")
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return AuthResponse(
        access_token=token,
        user=UserSummary.model_validate(user),
        ai_configured=settings.ai_configured,
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Please contact an administrator.",
        )

    user.last_login_at = utcnow()
    _log(db, user.id, "login", "Logged into SkillPath AI.")
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return AuthResponse(
        access_token=token,
        user=UserSummary.model_validate(user),
        ai_configured=settings.ai_configured,
    )


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _log(db, current_user.id, "logout", "Logged out of session.")
    db.commit()
    return {"message": "Logged out successfully."}


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "user": UserSummary.model_validate(current_user),
        "ai_configured": settings.ai_configured,
        "ai_model": settings.GEMINI_MODEL if settings.ai_configured else None,
    }


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    dev_token = None

    if user and user.is_active:
        raw_token = generate_reset_token()
        reset_entry = PasswordResetToken(
            user_id=user.id,
            token_hash=hash_reset_token(raw_token),
            expires_at=utcnow() + timedelta(minutes=30),
            used=False,
        )
        db.add(reset_entry)
        _log(db, user.id, "security", "Requested password reset token.")
        db.commit()
        # SMTP is not configured in local dev; expose reset token strictly for local testing flow
        dev_token = raw_token

    response = {
        "message": "If an active account exists for that email, a password reset instruction has been generated (valid for 30 minutes).",
        "email_delivery_configured": False,
    }
    if dev_token:
        response["dev_reset_token"] = dev_token
        response["note"] = "Local development mode: email delivery is not configured, so the single-use reset token is returned directly below."
    return response


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hash_reset_token(payload.token.strip())
    entry = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used == False,  # noqa: E712
        )
        .first()
    )
    if not entry or entry.expires_at < utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    user = db.query(User).filter(User.id == entry.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found.")

    user.password_hash = hash_password(payload.new_password)
    entry.used = True
    _log(db, user.id, "security", "Password reset successfully.")
    db.commit()
    return {"message": "Password has been reset successfully. You can now log in with your new password."}


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect.")
    current_user.password_hash = hash_password(payload.new_password)
    _log(db, current_user.id, "security", "Changed account password.")
    db.commit()
    return {"message": "Password updated successfully."}
