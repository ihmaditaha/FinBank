from abc import ABC, abstractmethod

from app.core.constants import RoleEnum, StatutEnum
from app.modules.users.schemas import (
    UserCreate,
    UserRead,
    UserStatusUpdate,
    UserUpdate,
)


class UserService(ABC):
    @abstractmethod
    def create_user(self, payload: UserCreate) -> UserRead:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: int) -> UserRead:
        pass

    @abstractmethod
    def list_users(
        self,
        role: RoleEnum | None = None,
        statut: StatutEnum | None = None,
        search: str | None = None,
    ) -> list[UserRead]:
        pass

    @abstractmethod
    def update_user(self, user_id: int, payload: UserUpdate) -> UserRead:
        pass

    @abstractmethod
    def update_user_status(self, user_id: int, payload: UserStatusUpdate) -> UserRead:
        pass
