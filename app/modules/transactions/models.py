from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import TypeTransactionEnum
from app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    type: Mapped[TypeTransactionEnum] = mapped_column(
        SQLEnum(TypeTransactionEnum, name="type_transaction_enum"), nullable=False, index=True
    )
    montant: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    motif: Mapped[str | None] = mapped_column(String(255), nullable=True)

c