from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.constants import TypeTransactionEnum
from app.modules.transactions.models import Depot, Retrait, Transaction, Virement


class TransactionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_daily_withdrawal_total(self, account_id: int, target_date: datetime | None = None) -> Decimal:
        now = target_date or datetime.now(timezone.utc)
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)

        stmt = (
            select(func.coalesce(func.sum(Transaction.montant), Decimal("0.00")))
            .join(Retrait, Retrait.id_transaction == Transaction.id)
            .where(
                Retrait.id_compte == account_id,
                Transaction.type == TypeTransactionEnum.RETRAIT,
                Transaction.date >= start_of_day,
                Transaction.date <= end_of_day,
            )
        )
        return self.db.scalar(stmt) or Decimal("0.00")

    def add(self, entity: object) -> None:
        self.db.add(entity)

    def flush(self) -> None:
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def get_by_id(self, tx_id: int) -> Transaction | None:
        stmt = (
            select(Transaction)
            .options(
                joinedload(Transaction.depot),
                joinedload(Transaction.retrait),
                joinedload(Transaction.virement),
            )
            .where(Transaction.id == tx_id)
        )
        return self.db.scalar(stmt)

    def list_transactions(
        self,
        compte_id: int | None = None,
        type_tx: TypeTransactionEnum | None = None,
        date_min: datetime | None = None,
        date_max: datetime | None = None,
        montant_min: Decimal | None = None,
        montant_max: Decimal | None = None,
    ) -> list[Transaction]:
        stmt = (
            select(Transaction)
            .outerjoin(Depot, Depot.id_transaction == Transaction.id)
            .outerjoin(Retrait, Retrait.id_transaction == Transaction.id)
            .outerjoin(Virement, Virement.id_transaction == Transaction.id)
            .options(
                joinedload(Transaction.depot),
                joinedload(Transaction.retrait),
                joinedload(Transaction.virement),
            )
        )

        if compte_id is not None:
            stmt = stmt.where(
                or_(
                    Depot.id_compte == compte_id,
                    Retrait.id_compte == compte_id,
                    Virement.id_compte_source == compte_id,
                    Virement.id_compte_destination == compte_id,
                )
            )
        if type_tx is not None:
            stmt = stmt.where(Transaction.type == type_tx)
        if date_min is not None:
            stmt = stmt.where(Transaction.date >= date_min)
        if date_max is not None:
            stmt = stmt.where(Transaction.date <= date_max)
        if montant_min is not None:
            stmt = stmt.where(Transaction.montant >= montant_min)
        if montant_max is not None:
            stmt = stmt.where(Transaction.montant <= montant_max)


        items_stmt = (
            stmt.order_by(Transaction.date.desc(), Transaction.id.desc())
        )
        items = list(self.db.scalars(items_stmt).unique().all())
        return items