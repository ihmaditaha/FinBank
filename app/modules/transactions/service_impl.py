from datetime import datetime
from decimal import Decimal

from app.core.constants import ACCOUNT_RULES, TypeTransactionEnum
from app.modules.accounts.service import AccountService
from app.modules.transactions.exceptions import (
    InsufficientBalanceException,
    InvalidTransferException,
    WithdrawalDailyLimitExceededException,
    WithdrawalOperationLimitExceededException,
)
from app.modules.transactions.mapper import to_transaction_read
from app.modules.transactions.models import Depot, Retrait, Transaction, Virement
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepotCreate,
    RetraitCreate,
    TransactionRead,
    VirementCreate,
)
from app.modules.transactions.service import TransactionService


class TransactionServiceImpl(TransactionService):
    def __init__(
        self,
        repository: TransactionRepository,
        account_service: AccountService,
    ) -> None:
        self.repository = repository
        self.account_service = account_service

    def make_deposit(self, payload: DepotCreate) -> TransactionRead:
        try:
            compte = self.account_service.get_active_account_for_update(payload.id_compte)

            compte.solde += payload.montant

            tx = Transaction(
                type=TypeTransactionEnum.DEPOT,
                montant=payload.montant,
                motif=payload.motif,
            )
            self.repository.add(tx)
            self.repository.flush()

            depot = Depot(id_transaction=tx.id, id_compte=compte.id)
            self.repository.add(depot)

            self.repository.commit()
            loaded = self.repository.get_by_id(tx.id)
            return to_transaction_read(loaded)  # type: ignore[arg-type]
        except Exception:
            self.repository.rollback()
            raise

    def make_withdrawal(self, payload: RetraitCreate) -> TransactionRead:
        try:
            compte = self.account_service.get_active_account_for_update(payload.id_compte)
            rules = ACCOUNT_RULES[compte.type_compte]

            max_op = rules["max_retrait_operation"]
            if payload.montant > max_op:
                raise WithdrawalOperationLimitExceededException(
                    limit=max_op, requested=payload.montant
                )

            daily_total = self.repository.get_daily_withdrawal_total(compte.id)
            max_daily = rules["max_retrait_journalier"]
            if daily_total + payload.montant > max_daily:
                raise WithdrawalDailyLimitExceededException(
                    limit=max_daily,
                    current_total=daily_total,
                    requested=payload.montant,
                )

            if compte.solde < payload.montant:
                raise InsufficientBalanceException(
                    account_id=compte.id,
                    balance=compte.solde,
                    requested=payload.montant,
                )

            compte.solde -= payload.montant

            tx = Transaction(
                type=TypeTransactionEnum.RETRAIT,
                montant=payload.montant,
                motif=payload.motif,
            )
            self.repository.add(tx)
            self.repository.flush()

            retrait = Retrait(id_transaction=tx.id, id_compte=compte.id)
            self.repository.add(retrait)

            self.repository.commit()
            loaded = self.repository.get_by_id(tx.id)
            return to_transaction_read(loaded)  # type: ignore[arg-type]
        except Exception:
            self.repository.rollback()
            raise

    def make_transfer(self, payload: VirementCreate) -> TransactionRead:
        if payload.id_compte_source == payload.id_compte_destination:
            raise InvalidTransferException(
                "Les comptes source et destination doivent être distincts."
            )

        try:
            # Lock in consistent ID order to prevent deadlocks
            first_id, second_id = sorted(
                [payload.id_compte_source, payload.id_compte_destination]
            )
            first_acc = self.account_service.get_active_account_for_update(first_id)
            second_acc = self.account_service.get_active_account_for_update(second_id)

            source = first_acc if first_acc.id == payload.id_compte_source else second_acc
            dest = second_acc if second_acc.id == payload.id_compte_destination else first_acc

            if source.id_user != dest.id_user:
                raise InvalidTransferException(
                    "Le virement est autorisé uniquement entre deux comptes du même client."
                )

            if source.solde < payload.montant:
                raise InsufficientBalanceException(
                    account_id=source.id,
                    balance=source.solde,
                    requested=payload.montant,
                )

            source.solde -= payload.montant
            dest.solde += payload.montant

            tx = Transaction(
                type=TypeTransactionEnum.VIREMENT,
                montant=payload.montant,
                motif=payload.motif,
            )
            self.repository.add(tx)
            self.repository.flush()

            virement = Virement(
                id_transaction=tx.id,
                id_compte_source=source.id,
                id_compte_destination=dest.id,
            )
            self.repository.add(virement)

            self.repository.commit()
            loaded = self.repository.get_by_id(tx.id)
            return to_transaction_read(loaded)  # type: ignore[arg-type]
        except Exception:
            self.repository.rollback()
            raise

    def list_transactions(
        self,
        compte_id: int | None = None,
        type_tx: TypeTransactionEnum | None = None,
        date_min: datetime | None = None,
        date_max: datetime | None = None,
        montant_min: Decimal | None = None,
        montant_max: Decimal | None = None,
    ) -> list[TransactionRead]:
        txs= self.repository.list_transactions(
            compte_id=compte_id,
            type_tx=type_tx,
            date_min=date_min,
            date_max=date_max,
            montant_min=montant_min,
            montant_max=montant_max,
        )
        items = [to_transaction_read(tx) for tx in txs]
        return items