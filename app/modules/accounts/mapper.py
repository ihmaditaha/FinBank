from app.modules.accounts.models import Compte
from app.modules.accounts.schemas import AccountRead


def to_account_read(compte: Compte) -> AccountRead:
    return AccountRead(
        id=compte.id,
        numero_compte=compte.numero_compte,
        solde=compte.solde,
        type_compte=compte.type_compte,
        statut=compte.statut,
        date_ouverture=compte.date_ouverture,
        id_user=compte.id_user,
    )