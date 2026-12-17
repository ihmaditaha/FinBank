from decimal import Decimal
from uuid import uuid4

from app.core.constants import StatutEnum, TypeCompteEnum
from app.modules.accounts.exceptions import (
    AccountBlockedException,
    AccountNotFoundException,
    MaxAccountTypeReachedException,
)
from app.modules.accounts.mapper import to_account_read
from app.modules.accounts.models import Compte
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.schemas import AccountCreate, AccountRead, AccountStatusUpdate
from app.modules.accounts.service import AccountService
from app.modules.users.service import UserService


class AccountServiceImpl(AccountService):
    def __init__(
        self,
        repository: AccountRepository,
        user_service: UserService,
    ) -> None:
        self.repository = repository
        self.user_service = user_service

    def _generate_account_number(self, type_compte: TypeCompteEnum) -> str:
        prefix = "CR" if type_compte == TypeCompteEnum.COURANT else "EP"
        while True:
            candidate = f"MA-{prefix}-{uuid4().hex[:12].upper()}"
            if self.repository.get_by_number(candidate) is None:
                return candidate

    def create_account(self, payload: AccountCreate) -> AccountRead:
        self.user_service.ensure_active_client(payload.id_user)

        existing = self.repository.get_by_user_and_type(
            user_id=payload.id_user,
            type_compte=payload.type_compte,
        )
        if existing is not None:
            raise MaxAccountTypeReachedException(
                user_id=payload.id_user,
                type_compte=payload.type_compte.value,
            )

        compte = Compte(
            numero_compte=self._generate_account_number(payload.type_compte),
            solde=Decimal("0.00"),
            type_compte=payload.type_compte,
            statut=StatutEnum.ACTIF,
            id_user=payload.id_user,
        )
        created = self.repository.create(compte)
        return to_account_read(created)

    def get_account_by_id(self, account_id: int) -> AccountRead:
        compte = self.repository.get_by_id(account_id)
        if compte is None:
            raise AccountNotFoundException(account_id)
        return to_account_read(compte)

    def list_accounts(
        self,
        user_id: int | None = None,
        gestionnaire_id: int | None = None,
        type_compte: TypeCompteEnum | None = None,
        statut: StatutEnum | None = None,
        search: str | None = None,
    ) -> list[AccountRead]:
        accounts= self.repository.list_accounts(
            user_id=user_id,
            gestionnaire_id=gestionnaire_id,
            type_compte=type_compte,
            statut=statut,
            search=search,
        )
        items = [to_account_read(acc) for acc in accounts]
        return items

    def update_account_status(
        self, account_id: int, payload: AccountStatusUpdate
    ) -> AccountRead:
        compte = self.repository.get_by_id(account_id)
        if compte is None:
            raise AccountNotFoundException(account_id)

        compte.statut = payload.statut
        updated = self.repository.update(compte)
        return to_account_read(updated)

    def get_active_account_for_update(self, account_id: int) -> Compte:
        compte = self.repository.get_by_id_for_update(account_id)
        if compte is None:
            raise AccountNotFoundException(account_id)
        if compte.statut == StatutEnum.BLOQUE:
            raise AccountBlockedException(account_id)
        self.user_service.ensure_active_client(compte.id_user)
        return compte