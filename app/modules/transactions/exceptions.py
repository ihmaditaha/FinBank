from decimal import Decimal
from app.core.exceptions import BusinessRuleException


class InsufficientBalanceException(BusinessRuleException):
    def __init__(self, account_id: int, balance: Decimal, requested: Decimal) -> None:
        super().__init__(
            message=(
                f"Solde insuffisant sur le compte {account_id} "
                f"(disponible : {balance:.2f} MAD, demandé : {requested:.2f} MAD)."
            ),
            code="INSUFFICIENT_BALANCE",
        )


class WithdrawalOperationLimitExceededException(BusinessRuleException):
    def __init__(self, limit: Decimal, requested: Decimal) -> None:
        super().__init__(
            message=(
                f"Le montant demandé ({requested:.2f} MAD) dépasse le plafond "
                f"de retrait par opération ({limit:.2f} MAD)."
            ),
            code="WITHDRAWAL_OPERATION_LIMIT_EXCEEDED",
        )


class WithdrawalDailyLimitExceededException(BusinessRuleException):
    def __init__(self, limit: Decimal, current_total: Decimal, requested: Decimal) -> None:
        super().__init__(
            message=(
                f"Le plafond journalier de retrait ({limit:.2f} MAD) est dépassé "
                f"(déjà retiré aujourd'hui : {current_total:.2f} MAD, demandé : {requested:.2f} MAD)."
            ),
            code="WITHDRAWAL_DAILY_LIMIT_EXCEEDED",
        )


class InvalidTransferException(BusinessRuleException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="INVALID_TRANSFER")