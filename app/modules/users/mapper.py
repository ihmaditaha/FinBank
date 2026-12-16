from app.modules.users.models import User
from app.modules.users.schemas import UserRead


def to_user_read(user: User) -> UserRead:

    return UserRead(
        id=user.id,
        nom=user.nom,
        prenom=user.prenom,
        email=user.email,
        statut=user.statut,
        role=user.role.nom,
    )

