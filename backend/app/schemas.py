from datetime import datetime, date
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


# --- Auth ---

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    college_name: str = Field(default="", max_length=200)
    department: str = Field(default="", max_length=150)
    academic_year: str = Field(default="", max_length=50)

    @field_validator("full_name", "college_name", "department", "academic_year")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


class UserSummary(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    last_login_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserSummary
    ai_configured: bool


# --- Profile & Skills ---

class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    college_name: Optional[str] = Field(default=None, max_length=200)
    department: Optional[str] = Field(default=None, max_length=150)
    academic_year: Optional[str] = Field(default=None, max_length=50)
    technical_skills: Optional[list[str]] = None
    programming_languages: Optional[list[str]] = None
    interests: Optional[list[str]] = None
    preferred_career: Optional[str] = Field(default=None, max_length=150)
    knowledge_level: Optional[str] = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")
    career_goals: Optional[str] = Field(default=None, max_length=2000)
    daily_hours: Optional[float] = Field(default=None, ge=0.5, le=16.0)
    weekly_goal_tasks: Optional[int] = Field(default=None, ge=1, le=50)


class SkillCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    category: str = Field(default="Technical", pattern="^(Technical|Programming|Tool|Soft Skill)$")
    proficiency: str = Field(default="Beginner", pattern="^(Beginner|Intermediate|Advanced)$")


class SkillUpdateRequest(BaseModel):
    category: Optional[str] = Field(default=None, pattern="^(Technical|Programming|Tool|Soft Skill)$")
    proficiency: Optional[str] = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")


class SkillResponse(BaseModel):
    id: int
    name: str
    category: str
    proficiency: str
    source: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Careers ---

class CareerRecommendRequest(BaseModel):
    additional_context: str = Field(default="", max_length=1000)


class CareerSelectRequest(BaseModel):
    career_title: str = Field(..., min_length=2, max_length=150)


# --- Resumes ---

class ResumeJDCompareRequest(BaseModel):
    job_description: str = Field(..., min_length=30, max_length=15000)


# --- Roadmaps ---

class RoadmapGenerateRequest(BaseModel):
    career_goal: Optional[str] = Field(default=None, max_length=150)
    knowledge_level: Optional[str] = Field(default=None, pattern="^(Beginner|Intermediate|Advanced)$")
    available_hours_per_week: float = Field(default=10.0, ge=1.0, le=80.0)


class TopicProgressUpdateRequest(BaseModel):
    is_completed: bool
    time_spent_minutes: int = Field(default=0, ge=0, le=2000)
    notes: str = Field(default="", max_length=2000)


# --- Projects ---

class ProjectGenerateRequest(BaseModel):
    career_goal: Optional[str] = Field(default=None, max_length=150)
    difficulty_focus: str = Field(default="All", pattern="^(All|Beginner|Intermediate|Advanced)$")


class ProjectStatusUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(suggested|in_progress|completed)$")


# --- Interviews ---

class InterviewStartRequest(BaseModel):
    career_role: Optional[str] = Field(default=None, max_length=150)
    category: str = Field(default="Technical", pattern="^(Technical|HR|Programming|Aptitude)$")
    difficulty: str = Field(default="Intermediate", pattern="^(Beginner|Intermediate|Advanced)$")
    question_count: int = Field(default=4, ge=2, le=8)


class InterviewAnswerSubmitRequest(BaseModel):
    answer: str = Field(..., min_length=5, max_length=6000)


# --- Chat ---

class ChatSendRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=3000)
    session_id: str = Field(default="default", min_length=1, max_length=64)
    language: str = Field(default="auto", pattern="^(auto|en|ta)$")


# --- Daily Tasks ---

class DailyTaskCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=220)
    description: str = Field(default="", max_length=1000)
    category: str = Field(default="Learning", pattern="^(Learning|Practice|Project|Interview|Resume)$")
    estimated_minutes: int = Field(default=30, ge=5, le=480)
    task_date: Optional[date] = None


class DailyTaskGenerateRequest(BaseModel):
    count: int = Field(default=4, ge=1, le=8)
    focus_area: str = Field(default="", max_length=200)


class DailyTaskUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    title: Optional[str] = Field(default=None, min_length=2, max_length=220)
    description: Optional[str] = Field(default=None, max_length=1000)


# --- Admin ---

class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[str] = Field(default=None, pattern="^(student|admin)$")
