from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import StatutEnum, TypeCompteEnum


class AccountCreate(BaseModel):
    id_user: int = Field(..., gt=0, description="ID du client propriétaire")
    type_compte: TypeCompteEnum = Field(..., description="COURANT ou EPARGNE")


class AccountStatusUpdate(BaseModel):
    statut: StatutEnum


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numero_compte: str
    solde: Decimal
    type_compte: TypeCompteEnum
    statut: StatutEnum
    date_ouverture: datetime
    id_user: int