
import pytest
from pydantic import ValidationError

from app.schemas.imported_user import (
    ImportedUserCreate,
    ImportedUserResponse,
)
from app.models.imported_user import ImportedUser


def test_imported_user_create_valid_data():
    user = ImportedUserCreate(
        name="John Doe",
        email="john@example.com",
        age=25,
    )

    assert user.name == "John Doe"
    assert user.email == "john@example.com"
    assert user.age == 25


@pytest.mark.parametrize("age", [1, 120])
def test_imported_user_create_accepts_age_boundaries(age):
    user = ImportedUserCreate(
        name="John Doe",
        email="john@example.com",
        age=age,
    )

    assert user.age == age


@pytest.mark.parametrize("age", [0, 121, -1])
def test_imported_user_create_rejects_invalid_age(age):
    with pytest.raises(ValidationError):
        ImportedUserCreate(
            name="John Doe",
            email="john@example.com",
            age=age,
        )


def test_imported_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        ImportedUserCreate(
            name="John Doe",
            email="not-an-email",
            age=25,
        )


def test_imported_user_create_rejects_empty_name():
    with pytest.raises(ValidationError):
        ImportedUserCreate(
            name="",
            email="john@example.com",
            age=25,
        )


def test_imported_user_response_from_orm():
    user = ImportedUser(
        id=1,
        name="John Doe",
        email="john@example.com",
        age=25,
    )

    response = ImportedUserResponse.model_validate(user)

    assert response.id == 1
    assert response.name == "John Doe"
    assert response.email == "john@example.com"
