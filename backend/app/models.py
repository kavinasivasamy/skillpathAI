from datetime import datetime, date, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    Float,
    DateTime,
    Date,
    ForeignKey,
    JSON,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(150), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), default="student", nullable=False)  # student | admin
    is_active = Column(Boolean, default=True, nullable=False)
    last_login_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    career_recommendations = relationship("CareerRecommendation", back_populates="user", cascade="all, delete-orphan")
    skills = relationship("Skill", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    learning_progress = relationship("LearningProgress", back_populates="user", cascade="all, delete-orphan")
    projects = relationship("ProjectRecommendation", back_populates="user", cascade="all, delete-orphan")
    interviews = relationship("MockInterview", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")
    daily_tasks = relationship("DailyTask", back_populates="user", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(255), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    college_name = Column(String(200), default="", nullable=False)
    department = Column(String(150), default="", nullable=False)
    academic_year = Column(String(50), default="", nullable=False)
    technical_skills = Column(JSON, default=list, nullable=False)
    programming_languages = Column(JSON, default=list, nullable=False)
    interests = Column(JSON, default=list, nullable=False)
    preferred_career = Column(String(150), default="", nullable=False)
    knowledge_level = Column(String(50), default="Beginner", nullable=False)  # Beginner | Intermediate | Advanced
    career_goals = Column(Text, default="", nullable=False)
    daily_hours = Column(Float, default=2.0, nullable=False)
    weekly_goal_tasks = Column(Integer, default=10, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_user_skill_name"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(60), default="Technical", nullable=False)  # Technical | Programming | Tool | Soft Skill
    proficiency = Column(String(40), default="Beginner", nullable=False)  # Beginner | Intermediate | Advanced
    source = Column(String(40), default="profile", nullable=False)  # profile | resume | roadmap | manual
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="skills")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    stored_path = Column(String(500), nullable=False)
    file_size = Column(Integer, default=0, nullable=False)
    page_count = Column(Integer, default=1, nullable=False)
    extracted_text = Column(Text, default="", nullable=False)
    score = Column(Float, default=0.0, nullable=False)
    analysis_json = Column(JSON, default=dict, nullable=False)
    jd_comparison_json = Column(JSON, default=dict, nullable=True)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="resumes")


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_title = Column(String(150), nullable=False)
    match_score = Column(Float, default=0.0, nullable=False)
    description = Column(Text, default="", nullable=False)
    reason = Column(Text, default="", nullable=False)
    required_skills = Column(JSON, default=list, nullable=False)
    programming_languages = Column(JSON, default=list, nullable=False)
    tools_technologies = Column(JSON, default=list, nullable=False)
    suggested_projects = Column(JSON, default=list, nullable=False)
    learning_resources = Column(JSON, default=list, nullable=False)
    possible_roles = Column(JSON, default=list, nullable=False)
    is_selected = Column(Boolean, default=False, nullable=False)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="career_recommendations")


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_goal = Column(String(150), nullable=False)
    title = Column(String(200), nullable=False)
    summary = Column(Text, default="", nullable=False)
    knowledge_level = Column(String(50), default="Beginner", nullable=False)
    available_hours_per_week = Column(Float, default=10.0, nullable=False)
    estimated_weeks = Column(Integer, default=12, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="roadmaps")
    topics = relationship(
        "RoadmapTopic",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        order_by="RoadmapTopic.order_index",
    )


class RoadmapTopic(Base):
    __tablename__ = "roadmap_topics"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="", nullable=False)
    objectives = Column(JSON, default=list, nullable=False)
    estimated_duration = Column(String(80), default="1 week", nullable=False)
    difficulty = Column(String(40), default="Beginner", nullable=False)
    resources = Column(JSON, default=list, nullable=False)
    exercises = Column(JSON, default=list, nullable=False)
    mini_projects = Column(JSON, default=list, nullable=False)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    roadmap = relationship("LearningRoadmap", back_populates="topics")
    progress_entries = relationship("LearningProgress", back_populates="topic", cascade="all, delete-orphan")


class LearningProgress(Base):
    __tablename__ = "learning_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("roadmap_topics.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(40), default="completed", nullable=False)  # in_progress | completed
    time_spent_minutes = Column(Integer, default=0, nullable=False)
    notes = Column(Text, default="", nullable=False)
    recorded_date = Column(Date, default=date.today, nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="learning_progress")
    topic = relationship("RoadmapTopic", back_populates="progress_entries")


class ProjectRecommendation(Base):
    __tablename__ = "project_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_goal = Column(String(150), default="", nullable=False)
    title = Column(String(200), nullable=False)
    problem_statement = Column(Text, default="", nullable=False)
    description = Column(Text, default="", nullable=False)
    technologies = Column(JSON, default=list, nullable=False)
    difficulty = Column(String(40), default="Beginner", nullable=False)  # Beginner | Intermediate | Advanced
    expected_outcome = Column(Text, default="", nullable=False)
    skills_gained = Column(JSON, default=list, nullable=False)
    status = Column(String(40), default="suggested", nullable=False)  # suggested | in_progress | completed
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="projects")


class MockInterview(Base):
    __tablename__ = "mock_interviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_role = Column(String(150), nullable=False)
    category = Column(String(60), default="Technical", nullable=False)  # Technical | HR | Programming | Aptitude
    difficulty = Column(String(40), default="Intermediate", nullable=False)
    status = Column(String(40), default="active", nullable=False)  # active | completed
    average_score = Column(Float, default=0.0, nullable=False)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="interviews")
    answers = relationship(
        "InterviewAnswer",
        back_populates="interview",
        cascade="all, delete-orphan",
        order_by="InterviewAnswer.order_index",
    )


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("mock_interviews.id", ondelete="CASCADE"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    question_type = Column(String(60), default="Technical", nullable=False)
    user_answer = Column(Text, default="", nullable=False)
    score = Column(Float, nullable=True)
    feedback = Column(Text, default="", nullable=False)
    strengths = Column(JSON, default=list, nullable=False)
    weaknesses = Column(JSON, default=list, nullable=False)
    improvements = Column(JSON, default=list, nullable=False)
    sample_answer = Column(Text, default="", nullable=False)
    answered_at = Column(DateTime, nullable=True)

    interview = relationship("MockInterview", back_populates="answers")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(String(64), default="default", nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant
    language = Column(String(20), default="en", nullable=False)  # en | ta
    content = Column(Text, nullable=False)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="chat_messages")


class DailyTask(Base):
    __tablename__ = "daily_tasks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    description = Column(Text, default="", nullable=False)
    category = Column(String(60), default="Learning", nullable=False)  # Learning | Practice | Project | Interview | Resume
    estimated_minutes = Column(Integer, default=30, nullable=False)
    task_date = Column(Date, default=date.today, nullable=False, index=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    source = Column(String(30), default="ai", nullable=False)  # ai | manual
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="daily_tasks")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_type = Column(String(60), nullable=False)
    description = Column(String(300), nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="activity_logs")
