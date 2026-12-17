from app.core.exceptions import BusinessRuleException, NotFoundException


class AccountNotFoundException(NotFoundException):
    def __init__(self, account_id: int) -> None:
        super().__init__(
            message=f"Compte avec l'id {account_id} introuvable.",
            code="ACCOUNT_NOT_FOUND",
        )


class MaxAccountTypeReachedException(BusinessRuleException):
    def __init__(self, user_id: int, type_compte: str) -> None:
        super().__init__(
            message=f"Le client {user_id} possède déjà un compte de type {type_compte}.",
            code="MAX_ACCOUNT_TYPE_REACHED",
        )


class AccountBlockedException(BusinessRuleException):
    def __init__(self, account_id: int) -> None:
        super().__init__(
            message=f"Le compte {account_id} est bloqué et ne peut effectuer ou recevoir d'opération.",
            code="ACCOUNT_BLOCKED",
        )