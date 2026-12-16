from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.models import Role, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_role_by_name(self, role_name: RoleEnum) -> Role | None:
        stmt = select(Role).where(Role.nom == role_name)
        return self.db.scalar(stmt)

    def get_by_id(self, user_id: int) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.role))
            .where(User.id == user_id)
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.role))
            .where(func.lower(User.email) == email.lower())
        )
        return self.db.scalar(stmt)

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id)

    def update(self, user: User) -> User:
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id)

    def list_users(
        self,
        role: RoleEnum | None = None,
        statut: StatutEnum | None = None,
        search: str | None = None,
    ) -> tuple[list[User], int]:
        stmt = (
            select(User)
            .join(User.role)
            .options(joinedload(User.role))
        )

        if role is not None:
            stmt = stmt.where(Role.nom == role)
        if statut is not None:
            stmt = stmt.where(User.statut == statut)

        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    User.nom.ilike(pattern),
                    User.prenom.ilike(pattern),
                    User.email.ilike(pattern),
                )
            )

        items_stmt = stmt.order_by(User.id.desc())
        items = list(self.db.scalars(items_stmt).unique().all())
        return items