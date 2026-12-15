import enum

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class RoleName(str, enum.Enum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"

class UserStatus(str, enum.Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"

class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )
    name: Mapped[RoleName] = mapped_column(
        Enum(RoleName, name="role_name"),
        unique=True,
        nullable=False,
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    status:Mapped[UserStatus] = mapped_column(
        Enum(UserStatus , name= "user_status"),
        default=UserStatus.ACTIF,
        nullable=False,
    )

    role_id:Mapped[int] = mapped_column(
        ForeignKey("roles.id"),
        nullable=False,
    )

    role:Mapped["Role"] = relationship()