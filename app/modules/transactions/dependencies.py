from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.accounts.dependencies import get_account_service
from app.modules.accounts.service import AccountService
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.service import TransactionService
from app.modules.transactions.service_impl import TransactionServiceImpl


def get_transaction_repository(db: Session = Depends(get_db)) -> TransactionRepository:
    return TransactionRepository(db)


def get_transaction_service(
    repository: TransactionRepository = Depends(get_transaction_repository),
    account_service: AccountService = Depends(get_account_service),
) -> TransactionService:
    return TransactionServiceImpl(repository=repository, account_service=account_service)