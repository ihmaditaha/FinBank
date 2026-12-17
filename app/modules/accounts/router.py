from fastapi import APIRouter, Depends, Query, status

from app.core.constants import StatutEnum, TypeCompteEnum
from app.modules.accounts.dependencies import get_account_service
from app.modules.accounts.schemas import AccountCreate, AccountRead, AccountStatusUpdate
from app.modules.accounts.service import AccountService

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.post(
    "",
    response_model=AccountRead,
    status_code=status.HTTP_201_CREATED,
    summary="Ouvrir un compte courant ou épargne pour un client actif",
)
def create_account(
    payload: AccountCreate,
    service: AccountService = Depends(get_account_service),
) -> AccountRead:
    return service.create_account(payload)


@router.get(
    "",
    response_model=list[AccountRead],
    summary="Lister, filtrer et paginer les comptes",
)
def list_accounts(
    user_id: int | None = Query(None, gt=0, description="Filtrer par ID client"),
    gestionnaire_id: int | None = Query(
        None, gt=0, description="Filtrer les comptes des clients d'un gestionnaire"
    ),
    type_compte: TypeCompteEnum | None = Query(None, description="COURANT ou EPARGNE"),
    statut: StatutEnum | None = Query(None, description="ACTIF ou BLOQUE"),
    search: str | None = Query(None, description="Recherche par numéro de compte"),
    service: AccountService = Depends(get_account_service),
) -> list[AccountRead]:
    return service.list_accounts(
        user_id=user_id,
        gestionnaire_id=gestionnaire_id,
        type_compte=type_compte,
        statut=statut,
        search=search,
    )


@router.get(
    "/{account_id}",
    response_model=AccountRead,
    summary="Consulter les détails et le solde d'un compte",
)
def get_account(
    account_id: int,
    service: AccountService = Depends(get_account_service),
) -> AccountRead:
    return service.get_account_by_id(account_id)


@router.patch(
    "/{account_id}/status",
    response_model=AccountRead,
    summary="Bloquer ou débloquer un compte",
)
def update_account_status(
    account_id: int,
    payload: AccountStatusUpdate,
    service: AccountService = Depends(get_account_service),
) -> AccountRead:
    return service.update_account_status(account_id, payload)