from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import StatutEnum, TypeCompteEnum
from app.core.database import Base


class Compte(Base):
    __tablename__ = "comptes"
    __table_args__ = (
        UniqueConstraint("id_user", "type_compte", name="uq_user_type_compte"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    numero_compte: Mapped[str] = mapped_column(
        String(32), unique=True, index=True, nullable=False
    )
    solde: Mapped[Decimal] = mapped_column(
        Numeric(15, 2), default=Decimal("0.00"), nullable=False
    )
    type_compte: Mapped[TypeCompteEnum] = mapped_column(
        SQLEnum(TypeCompteEnum, name="type_compte_enum"), nullable=False
    )
    statut: Mapped[StatutEnum] = mapped_column(
        SQLEnum(StatutEnum, name="statut_enum"),
        default=StatutEnum.ACTIF,
        nullable=False,
    )
    date_ouverture: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    id_user: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)