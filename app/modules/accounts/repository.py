from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import StatutEnum, TypeCompteEnum
from app.modules.accounts.models import Compte
from app.modules.users.models import Affectation


class AccountRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, account_id: int) -> Compte | None:
        stmt = select(Compte).where(Compte.id == account_id)
        return self.db.scalar(stmt)

    def get_by_id_for_update(self, account_id: int) -> Compte | None:
        """Pessimistic lock for atomic financial transactions."""
        stmt = select(Compte).where(Compte.id == account_id).with_for_update()
        return self.db.scalar(stmt)

    def get_by_number(self, numero_compte: str) -> Compte | None:
        stmt = select(Compte).where(Compte.numero_compte == numero_compte)
        return self.db.scalar(stmt)

    def get_by_user_and_type(
        self, user_id: int, type_compte: TypeCompteEnum
    ) -> Compte | None:
        stmt = select(Compte).where(
            Compte.id_user == user_id,
            Compte.type_compte == type_compte,
        )
        return self.db.scalar(stmt)

    def create(self, compte: Compte) -> Compte:
        self.db.add(compte)
        self.db.commit()
        self.db.refresh(compte)
        return compte

    def update(self, compte: Compte) -> Compte:
        self.db.commit()
        self.db.refresh(compte)
        return compte

    def list_accounts(
        self,
        user_id: int | None = None,
        gestionnaire_id: int | None = None,
        type_compte: TypeCompteEnum | None = None,
        statut: StatutEnum | None = None,
        search: str | None = None,
    ) -> list[Compte]:
        stmt = select(Compte)

        if user_id is not None:
            stmt = stmt.where(Compte.id_user == user_id)
        if gestionnaire_id is not None:
            stmt = stmt.join(Affectation, Affectation.id_client == Compte.id_user).where(
                Affectation.id_gestionnaire == gestionnaire_id
            )
        if type_compte is not None:
            stmt = stmt.where(Compte.type_compte == type_compte)
        if statut is not None:
            stmt = stmt.where(Compte.statut == statut)
        if search:
            stmt = stmt.where(Compte.numero_compte.ilike(f"%{search.strip()}%"))
            
        items_stmt = (
            stmt.order_by(Compte.id.desc())
        )
        items = list(self.db.scalars(items_stmt).all())
        return items