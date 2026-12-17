from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.exceptions import (
    EmailAlreadyExistsException,
    InvalidAssignmentException,
    RoleNotFoundException,
    UserBlockedException,
    UserNotFoundException,
)
from app.modules.users.mapper import to_affectation_read, to_user_read
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    AffectationCreate,
    AffectationRead,
    UserCreate,
    UserRead,
    UserStatusUpdate,
    UserUpdate,
)
from app.modules.users.service import UserService


class UserServiceImpl(UserService):
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def create_user(self, payload: UserCreate) -> UserRead:
        if self.repository.get_by_email(payload.email) is not None:
            raise EmailAlreadyExistsException(payload.email)

        role = self.repository.get_role_by_name(payload.role)
        if role is None:
            raise RoleNotFoundException(payload.role.value)

        user = User(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            email=payload.email.lower(),
            statut=StatutEnum.ACTIF,
            id_role=role.id,
        )
        created = self.repository.create(user)
        return to_user_read(created)

    def get_user_by_id(self, user_id: int) -> UserRead:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)
        return to_user_read(user)

    def list_users(
        self,
        role: RoleEnum | None = None,
        statut: StatutEnum | None = None,
        gestionnaire_id: int | None = None,
        search: str | None = None,
    ) -> list[UserRead]:
        users= self.repository.list_users(
            role=role,
            statut=statut,
            gestionnaire_id=gestionnaire_id,
            search=search,
        )
        items = [to_user_read(u) for u in users]
        return items

    def update_user(self, user_id: int, payload: UserUpdate) -> UserRead:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)
        if user.statut == StatutEnum.BLOQUE:
            raise UserBlockedException(user_id)

        if payload.email is not None and payload.email.lower() != user.email.lower():
            if self.repository.get_by_email(payload.email) is not None:
                raise EmailAlreadyExistsException(payload.email)
            user.email = payload.email.lower()

        if payload.nom is not None:
            user.nom = payload.nom.strip()
        if payload.prenom is not None:
            user.prenom = payload.prenom.strip()

        updated = self.repository.update(user)
        return to_user_read(updated)

    def update_user_status(self, user_id: int, payload: UserStatusUpdate) -> UserRead:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)

        user.statut = payload.statut
        updated = self.repository.update(user)
        return to_user_read(updated)

    def assign_client_to_gestionnaire(self, payload: AffectationCreate) -> AffectationRead:
        client = self.repository.get_by_id(payload.id_client)
        if client is None:
            raise UserNotFoundException(payload.id_client)
        if client.role.nom != RoleEnum.CLIENT:
            raise InvalidAssignmentException("L'utilisateur cible doit avoir le rôle CLIENT.")

        gestionnaire = self.repository.get_by_id(payload.id_gestionnaire)
        if gestionnaire is None:
            raise UserNotFoundException(payload.id_gestionnaire)
        if gestionnaire.role.nom != RoleEnum.GESTIONNAIRE:
            raise InvalidAssignmentException(
                "L'utilisateur affecté doit avoir le rôle GESTIONNAIRE."
            )
        if gestionnaire.statut == StatutEnum.BLOQUE:
            raise InvalidAssignmentException(
                "Impossible d'affecter un client à un gestionnaire bloqué."
            )

        affectation = self.repository.upsert_affectation(
            client_id=client.id,
            gestionnaire_id=gestionnaire.id,
        )
        return to_affectation_read(affectation)

    def ensure_active_client(self, user_id: int) -> UserRead:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)
        if user.role.nom != RoleEnum.CLIENT:
            raise InvalidAssignmentException("Seuls les utilisateurs de rôle CLIENT peuvent détenir un compte.")
        if user.statut == StatutEnum.BLOQUE:
            raise UserBlockedException(user_id)
        return to_user_read(user)