from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.exceptions import (
    EmailAlreadyExistsException,
    RoleNotFoundException,
    UserBlockedException,
    UserNotFoundException,
)
from app.modules.users.mapper import to_user_read
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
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
        search: str | None = None,
    ) -> list[UserRead]:
        users= self.repository.list_users(
            role=role,
            statut=statut,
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