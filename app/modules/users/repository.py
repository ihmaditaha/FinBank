from datetime import datetime, timezone
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.models import Affectation, Role, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_role_by_name(self, role_name: RoleEnum) -> Role | None:
        stmt = select(Role).where(Role.nom == role_name)
        return self.db.scalar(stmt)

    def get_by_id(self, user_id: int) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.role), joinedload(User.affectation_client))
            .where(User.id == user_id)
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> User | None:
        stmt = (
            select(User)
            .options(joinedload(User.role), joinedload(User.affectation_client))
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
        gestionnaire_id: int | None = None,
        search: str | None = None,
    ) -> list[User]:
        stmt = (
            select(User)
            .join(User.role)
            .options(joinedload(User.role), joinedload(User.affectation_client))
        )

        if role is not None:
            stmt = stmt.where(Role.nom == role)
        if statut is not None:
            stmt = stmt.where(User.statut == statut)
        if gestionnaire_id is not None:
            stmt = stmt.join(Affectation, Affectation.id_client == User.id).where(
                Affectation.id_gestionnaire == gestionnaire_id
            )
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

    def get_affectation_by_client(self, client_id: int) -> Affectation | None:
        stmt = select(Affectation).where(Affectation.id_client == client_id)
        return self.db.scalar(stmt)

    def upsert_affectation(self, client_id: int, gestionnaire_id: int) -> Affectation:
        affectation = self.get_affectation_by_client(client_id)
        if affectation is None:
            affectation = Affectation(
                id_client=client_id,
                id_gestionnaire=gestionnaire_id,
                date_affectation=datetime.now(timezone.utc),
            )
            self.db.add(affectation)
        else:
            affectation.id_gestionnaire = gestionnaire_id
            affectation.date_affectation = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(affectation)
        return affectation