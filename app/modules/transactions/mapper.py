from app.modules.transactions.models import Transaction
from app.modules.transactions.schemas import TransactionRead


def to_transaction_read(tx: Transaction) -> TransactionRead:
    id_compte = None
    id_compte_source = None
    id_compte_destination = None

    if tx.depot is not None:
        id_compte = tx.depot.id_compte
    elif tx.retrait is not None:
        id_compte = tx.retrait.id_compte
    elif tx.virement is not None:
        id_compte_source = tx.virement.id_compte_source
        id_compte_destination = tx.virement.id_compte_destination

    return TransactionRead(
        id=tx.id,
        type=tx.type,
        montant=tx.montant,
        date=tx.date,
        motif=tx.motif,
        id_compte=id_compte,
        id_compte_source=id_compte_source,
        id_compte_destination=id_compte_destination,
    )