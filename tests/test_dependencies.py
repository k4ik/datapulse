from fastapi import HTTPException
import pytest

from app.core.dependencies import get_current_user
from app.core.jwt import create_access_token
from app.models.user import User
from app.services.auth import register_user


def test_get_current_user_success(db_session):
    user = register_user(
        db=db_session,
        email="dependency@example.com",
        password="StrongPassword123",
    )

    token = create_access_token({"sub": str(user.id)})

    current_user = get_current_user(
        token=token,
        db=db_session,
    )

    assert current_user.id == user.id
    assert current_user.email == user.email


def test_get_current_user_invalid_token(db_session):
    with pytest.raises(HTTPException) as exc:
        get_current_user(
            token="invalid.token.value",
            db=db_session,
        )

    assert exc.value.status_code == 401


def test_get_current_user_nonexistent_user(db_session):
    token = create_access_token({"sub": "999999"})

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            token=token,
            db=db_session,
        )

    assert exc.value.status_code == 401