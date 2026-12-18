import pytest
from pydantic import ValidationError

from app.schemas.auth import UserRegister


def test_valid_user_registration():
    user = UserRegister(
        email="test@example.com",
        password="MyPassword123",
    )

    assert user.email == "test@example.com"
    assert user.password == "MyPassword123"


def test_password_too_short():
    with pytest.raises(ValidationError):
        UserRegister(
            email="test@example.com",
            password="short",
        )


def test_password_too_long():
    with pytest.raises(ValidationError):
        UserRegister(
            email="test@example.com",
            password="a" * 129,
        )

def test_invalid_email():
    with pytest.raises(ValidationError):
        UserRegister(
            email="not-an-email",
            password="MyPassword123",
        )