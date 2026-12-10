
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.user_stats import UserStats
from app.schemas.user import UserCreate
from app.core.security import hash_password


def register_user(db: Session, user_data: UserCreate) -> User:
    existing_user = db.query(User).filter(
        (User.email == user_data.email) |
        (User.username == user_data.username)
    ).first()

    if existing_user:
        raise ValueError("Username or email already registered")

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
    )

    try:
        db.add(new_user)
        db.flush()

        new_stats = UserStats(user_id=new_user.id)
        db.add(new_stats)

        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise
