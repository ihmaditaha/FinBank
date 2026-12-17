from abc import ABC, abstractmethod

from app.core.constants import StatutEnum, TypeCompteEnum
from app.modules.accounts.models import Compte
from app.modules.accounts.schemas import AccountCreate, AccountRead, AccountStatusUpdate


class AccountService(ABC):
    @abstractmethod
    def create_account(self, payload: AccountCreate) -> AccountRead:
        pass

    @abstractmethod
    def get_account_by_id(self, account_id: int) -> AccountRead:
        pass

    @abstractmethod
    def list_accounts(
        self,
        user_id: int | None = None,
        gestionnaire_id: int | None = None,
        type_compte: TypeCompteEnum | None = None,
        statut: StatutEnum | None = None,
        search: str | None = None,
    ) -> list[AccountRead]:
        pass

    @abstractmethod
    def update_account_status(
        self, account_id: int, payload: AccountStatusUpdate
    ) -> AccountRead:
        pass

    @abstractmethod
    def get_active_account_for_update(self, account_id: int) -> Compte:
        pass