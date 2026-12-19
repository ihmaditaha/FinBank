from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import TypeTransactionEnum


class DepotCreate(BaseModel):
    id_compte: int = Field(..., gt=0)
    montant: Decimal = Field(..., gt=0, decimal_places=2)
    motif: str | None = Field(None, max_length=255)


class RetraitCreate(BaseModel):
    id_compte: int = Field(..., gt=0)
    montant: Decimal = Field(..., gt=0, decimal_places=2)
    motif: str | None = Field(None, max_length=255)


class VirementCreate(BaseModel):
    id_compte_source: int = Field(..., gt=0)
    id_compte_destination: int = Field(..., gt=0)
    montant: Decimal = Field(..., gt=0, decimal_places=2)
    motif: str | None = Field(None, max_length=255)


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: TypeTransactionEnum
    montant: Decimal
    date: datetime
    motif: str | None = None
    id_compte: int | None = None
    id_compte_source: int | None = None
    id_compte_destination: int | None = None