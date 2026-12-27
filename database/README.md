# Database Directory

By default, **SkillPath AI** stores its SQLite database here as `skillpath_ai.db` (created automatically when the FastAPI backend starts).

## Migrating to PostgreSQL

The SQLAlchemy ORM models in `backend/app/models.py` use standard, portable column types (`Integer`, `String`, `Text`, `Boolean`, `Float`, `DateTime`, `Date`, `JSON`).

To switch to PostgreSQL:

1. Install the PostgreSQL driver:
   ```bash
   pip install psycopg2-binary
   ```
2. Update `DATABASE_URL` in `.env`:
   ```env
   DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST:5432/skillpath_ai
   ```
3. Restart the backend — SQLAlchemy will create all tables automatically (or use Alembic for versioned migrations in production).
