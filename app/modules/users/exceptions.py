from app.core.exceptions import (
    BusinessRuleException,
    ConflictException,
    NotFoundException,
)


class UserNotFoundException(NotFoundException):
    def __init__(self, user_id: int) -> None:
        super().__init__(
            message=f"Utilisateur avec l'id {user_id} introuvable.",
            code="USER_NOT_FOUND",
        )


class RoleNotFoundException(NotFoundException):
    def __init__(self, role_name: str) -> None:
        super().__init__(
            message=f"Rôle '{role_name}' introuvable en base de données.",
            code="ROLE_NOT_FOUND",
        )


class EmailAlreadyExistsException(ConflictException):
    def __init__(self, email: str) -> None:
        super().__init__(
            message=f"L'adresse email '{email}' est déjà utilisée.",
            code="EMAIL_ALREADY_EXISTS",
        )


class UserBlockedException(BusinessRuleException):
    def __init__(self, user_id: int) -> None:
        super().__init__(
            message=f"L'utilisateur {user_id} est bloqué et ne peut effectuer aucune opération.",
            code="USER_BLOCKED",
        )


class InvalidAssignmentException(BusinessRuleException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, code="INVALID_ASSIGNMENT")