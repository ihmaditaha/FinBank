from datetime import datetime, timezone
from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import RoleEnum, StatutEnum
from app.core.database import Base


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[RoleEnum] = mapped_column(
        SQLEnum(RoleEnum, name="role_enum"), unique=True, nullable=False
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    statut: Mapped[StatutEnum] = mapped_column(
        SQLEnum(StatutEnum, name="statut_enum"),
        default=StatutEnum.ACTIF,
        nullable=False,
    )
    id_role: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    role: Mapped["Role"] = relationship("Role")
    affectation_client: Mapped["Affectation | None"] = relationship(
        "Affectation",
        foreign_keys="Affectation.id_client",
        back_populates="client",
        uselist=False,
    )
    clients_geres: Mapped[list["Affectation"]] = relationship(
        "Affectation",
        foreign_keys="Affectation.id_gestionnaire",
        back_populates="gestionnaire",
    )


class Affectation(Base):
    __tablename__ = "affectations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    id_client: Mapped[int] = mapped_column(
        ForeignKey("users.id"), unique=True, nullable=False
    )
    id_gestionnaire: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    date_affectation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    client: Mapped["User"] = relationship(
        "User", foreign_keys=[id_client], back_populates="affectation_client"
    )
    gestionnaire: Mapped["User"] = relationship(
        "User", foreign_keys=[id_gestionnaire], back_populates="clients_geres"
    )