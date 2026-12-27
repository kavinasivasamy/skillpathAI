"""Initial database seeding (default admin account only if missing)."""

import logging
from sqlalchemy.orm import Session

from app.config import settings
from app.models import User, StudentProfile
from app.security import hash_password

logger = logging.getLogger("skillpath.seed")


def seed_initial_data(db: Session) -> None:
    admin = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
    if not admin:
        admin = User(
            email=settings.ADMIN_EMAIL,
            full_name=settings.ADMIN_NAME,
            password_hash=hash_password(settings.ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.flush()
        db.add(StudentProfile(user_id=admin.id, department="Administration"))
        db.commit()
        logger.info("Seeded default admin account: %s", settings.ADMIN_EMAIL)
