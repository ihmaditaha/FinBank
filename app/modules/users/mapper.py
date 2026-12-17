from app.modules.users.models import Affectation, User
from app.modules.users.schemas import AffectationRead, UserRead


def to_user_read(user: User) -> UserRead:
    gestionnaire_id = (
        user.affectation_client.id_gestionnaire
        if user.affectation_client is not None
        else None
    )
    return UserRead(
        id=user.id,
        nom=user.nom,
        prenom=user.prenom,
        email=user.email,
        statut=user.statut,
        role=user.role.nom,
        id_gestionnaire=gestionnaire_id,
    )


def to_affectation_read(affectation: Affectation) -> AffectationRead:
    return AffectationRead(
        id=affectation.id,
        id_client=affectation.id_client,
        id_gestionnaire=affectation.id_gestionnaire,
        date_affectation=affectation.date_affectation,
    )