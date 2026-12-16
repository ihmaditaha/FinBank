from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import select

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.exception_handlers import register_exception_handlers
from app.modules.users.models import Role, RoleEnum
from app.modules.users.router import router as users_router



def seed_roles() -> None:
    """Ensure CLIENT, GESTIONNAIRE, and ADMIN roles exist in the database."""
    db = SessionLocal()
    try:
        for role_enum in RoleEnum:
            exists = db.scalar(select(Role).where(Role.nom == role_enum))
            if exists is None:
                db.add(Role(nom=role_enum))
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_roles()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(users_router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}