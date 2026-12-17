from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.accounts.repository import AccountRepository
from app.modules.accounts.service import AccountService
from app.modules.accounts.service_impl import AccountServiceImpl
from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


def get_account_repository(db: Session = Depends(get_db)) -> AccountRepository:
    return AccountRepository(db)


def get_account_service(
    repository: AccountRepository = Depends(get_account_repository),
    user_service: UserService = Depends(get_user_service),
) -> AccountService:
    return AccountServiceImpl(repository=repository, user_service=user_service)