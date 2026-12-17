from fastapi import APIRouter, Depends, Query, status

from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.dependencies import get_user_service
from app.modules.users.schemas import (
    AffectationCreate,
    AffectationRead,
    UserCreate,
    UserRead,
    UserStatusUpdate,
    UserUpdate,
)
from app.modules.users.service import UserService

router = APIRouter(tags=["Users & Affectations"])


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un utilisateur (Client, Gestionnaire ou Admin)",
)
def create_user(
    payload: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return service.create_user(payload)


@router.get(
    "/users",
    response_model=list[UserRead],
    summary="Lister, filtrer et paginer les utilisateurs",
)
def list_users(
    role: RoleEnum | None = Query(None, description="Filtrer par rôle"),
    statut: StatutEnum | None = Query(None, description="Filtrer par statut"),
    gestionnaire_id: int | None = Query(
        None, gt=0, description="Filtrer les clients d'un gestionnaire"
    ),
    search: str | None = Query(None, description="Recherche par nom, prénom ou email"),
    service: UserService = Depends(get_user_service),
) -> list[UserRead]:
    return service.list_users(
        role=role,
        statut=statut,
        gestionnaire_id=gestionnaire_id,
        search=search,
    )


@router.get(
    "/users/{user_id}",
    response_model=UserRead,
    summary="Consulter les détails d'un utilisateur",
)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return service.get_user_by_id(user_id)


@router.patch(
    "/users/{user_id}",
    response_model=UserRead,
    summary="Modifier les informations d'un utilisateur actif",
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return service.update_user(user_id, payload)


@router.patch(
    "/users/{user_id}/status",
    response_model=UserRead,
    summary="Bloquer ou débloquer un utilisateur",
)
def update_user_status(
    user_id: int,
    payload: UserStatusUpdate,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    return service.update_user_status(user_id, payload)


@router.post(
    "/affectations",
    response_model=AffectationRead,
    status_code=status.HTTP_201_CREATED,
    summary="Affecter ou réaffecter un client à un gestionnaire actif",
)
def assign_client(
    payload: AffectationCreate,
    service: UserService = Depends(get_user_service),
) -> AffectationRead:
    return service.assign_client_to_gestionnaire(payload)