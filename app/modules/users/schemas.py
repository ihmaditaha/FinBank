from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.constants import RoleEnum, StatutEnum


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: RoleEnum


class UserCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    role: RoleEnum


class UserUpdate(BaseModel):
    nom: str | None = Field(None, min_length=2, max_length=100)
    prenom: str | None = Field(None, min_length=2, max_length=100)
    email: EmailStr | None = None


class UserStatusUpdate(BaseModel):
    statut: StatutEnum


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    email: EmailStr
    statut: StatutEnum
    role: RoleEnum

