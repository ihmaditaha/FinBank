from enum import Enum


class RoleEnum(str, Enum):
    CLIENT = "CLIENT"
    GESTIONNAIRE = "GESTIONNAIRE"
    ADMIN = "ADMIN"


class StatutEnum(str, Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class TypeCompteEnum(str, Enum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


class TypeTransactionEnum(str, Enum):
    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT = "VIREMENT"
