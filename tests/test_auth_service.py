import pytest
from sqlalchemy import select

from app.models.user import User
from app.services.auth import register_user, login_user
from app.core.security import verify_password
from app.services.auth import authenticate_user
from app.core.jwt import verify_access_token

def test_register_user(db_session):
    user = register_user(
        db=db_session,
        email="test@example.com",
        password="StrongPassword123",
    )

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.password_hash != "StrongPassword123"

    assert verify_password(
        "StrongPassword123",
        user.password_hash,
    )


def test_register_duplicate_email(db_session):
    register_user(
        db=db_session,
        email="test@example.com",
        password="StrongPassword123",
    )

    with pytest.raises(ValueError, match="Email already registered"):
        register_user(
            db=db_session,
            email="test@example.com",
            password="AnotherPassword123",
        )

def test_login_user_success(db_session):
    register_user(
        db=db_session,
        email="login@example.com",
        password="StrongPassword123",
    )

    user = login_user(
        db=db_session,
        email="login@example.com",
        password="StrongPassword123",
    )

    assert user.email == "login@example.com"


def test_login_user_wrong_password(db_session):
    register_user(
        db=db_session,
        email="login@example.com",
        password="StrongPassword123",
    )

    with pytest.raises(ValueError, match="Invalid email or password"):
        login_user(
            db=db_session,
            email="login@example.com",
            password="WrongPassword123",
        )


def test_login_user_unknown_email(db_session):
    with pytest.raises(ValueError, match="Invalid email or password"):
        login_user(
            db=db_session,
            email="unknown@example.com",
            password="StrongPassword123",
        )

def test_authenticate_user_success(db_session):
    register_user(
        db=db_session,
        email="auth@example.com",
        password="StrongPassword123",
    )

    token = authenticate_user(
        db=db_session,
        email="auth@example.com",
        password="StrongPassword123",
    )

    assert isinstance(token, str)
    assert len(token.split(".")) == 3

    payload = verify_access_token(token)

    assert payload["sub"] == "1"


def test_authenticate_user_invalid_credentials(db_session):
    register_user(
        db=db_session,
        email="auth@example.com",
        password="StrongPassword123",
    )

    with pytest.raises(ValueError, match="Invalid email or password"):
        authenticate_user(
            db=db_session,
            email="auth@example.com",
            password="WrongPassword123",
        )