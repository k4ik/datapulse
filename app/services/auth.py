from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.jwt import create_access_token
from app.models.user import User
from app.core.security import hash_password, verify_password


def register_user(db: Session, email: str, password: str) -> User:
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise ValueError("Email already registered")

    user = User(
        email=email,
        password_hash=hash_password(password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

def login_user(db: Session, email: str, password: str) -> User:
    user = db.scalar(
        select(User).where(User.email == email)
    )

    if user is None:
        raise ValueError("Invalid email or password")

    verified_password = verify_password(password, user.password_hash)

    if not verified_password:
        raise ValueError("Invalid email or password")

    return user

def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> str:
    user = login_user(db, email, password)

    access_token = create_access_token(
        {"sub": str(user.id)}
    )

    return access_token