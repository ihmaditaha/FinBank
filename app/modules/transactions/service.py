from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

from app.core.constants import TypeTransactionEnum
from app.modules.transactions.schemas import (
    DepotCreate,
    RetraitCreate,
    TransactionRead,
    VirementCreate,
)


class TransactionService(ABC):
    @abstractmethod
    def make_deposit(self, payload: DepotCreate) -> TransactionRead:
        pass

    @abstractmethod
    def make_withdrawal(self, payload: RetraitCreate) -> TransactionRead:
        pass

    @abstractmethod
    def make_transfer(self, payload: VirementCreate) -> TransactionRead:
        pass

    @abstractmethod
    def list_transactions(
        self,
        compte_id: int | None = None,
        type_tx: TypeTransactionEnum | None = None,
        date_min: datetime | None = None,
        date_max: datetime | None = None,
        montant_min: Decimal | None = None,
        montant_max: Decimal | None = None,
    ) -> list[TransactionRead]:
        pass