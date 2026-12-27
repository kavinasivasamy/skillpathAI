import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import (
    admin,
    auth,
    careers,
    chat,
    dashboard,
    interviews,
    profile,
    projects,
    resumes,
    roadmaps,
    skill_gap,
    tasks,
)
from app.seed import seed_initial_data

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
logger = logging.getLogger("skillpath.main")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    logger.info("SkillPath AI backend started (AI live mode: %s)", settings.ai_configured)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="AI-Powered Personal Career Roadmap & Skill Development Platform for College Students.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    messages = []
    for err in exc.errors()[:4]:
        loc = ".".join(str(x) for x in err.get("loc", []) if x != "body")
        msg = err.get("msg", "Invalid value")
        messages.append(f"{loc}: {msg}" if loc else msg)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "; ".join(messages) or "Invalid request payload."},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    logger.error("Unhandled server error: %s", type(exc).__name__, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected server error occurred. Please try again."},
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "ai_configured": settings.ai_configured,
        "ai_model": settings.GEMINI_MODEL if settings.ai_configured else None,
        "mode": "live_ai" if settings.ai_configured else "demo_mode",
    }


app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(careers.router)
app.include_router(resumes.router)
app.include_router(roadmaps.router)
app.include_router(skill_gap.router)
app.include_router(projects.router)
app.include_router(interviews.router)
app.include_router(chat.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)
app.include_router(admin.router)
