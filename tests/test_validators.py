
import pytest

from app.processors.validators import validate_user, validate_users


@pytest.mark.parametrize(
    ("row", "expected_error"),
    [
        ({"name": "", "email": "a@test.com", "age": 25}, "Name is required"),
        ({"name": "Alice", "email": "", "age": 25}, "A valid email is required"),
        ({"name": "Alice", "email": "invalid", "age": 25}, "A valid email is required"),
        ({"name": "Alice", "email": "a@test.com", "age": None}, "Age must be an integer"),
        ({"name": "Alice", "email": "a@test.com", "age": "abc"}, "Age must be an integer"),
        ({"name": "Alice", "email": "a@test.com", "age": 0}, "Age must be between 1 and 120"),
        ({"name": "Alice", "email": "a@test.com", "age": 121}, "Age must be between 1 and 120"),
    ],
)
def test_validate_user_rejects_invalid_data(row, expected_error):
    with pytest.raises(ValueError, match=expected_error):
        validate_user(row)


@pytest.mark.parametrize("age", [1, 120])
def test_validate_user_accepts_age_boundaries(age):
    result = validate_user({
        "name": " Alice ",
        "email": "ALICE@EXAMPLE.COM",
        "age": age,
    })

    assert result == {
        "name": "Alice",
        "email": "alice@example.com",
        "age": age,
    }


def test_validate_users_keeps_valid_and_rejected_rows():
    rows = [
        {"name": "Alice", "email": "alice@example.com", "age": 25},
        {"name": "", "email": "invalid", "age": "abc"},
        {"name": "Bob", "email": "bob@example.com", "age": 30},
    ]

    result = validate_users(rows)

    assert len(result["valid"]) == 2
    assert len(result["rejected"]) == 1
    assert result["rejected"][0]["row"] == 2
    assert result["rejected"][0]["data"] == rows[1]
    assert result["rejected"][0]["error"] == "Name is required"
