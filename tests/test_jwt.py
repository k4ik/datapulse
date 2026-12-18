import pytest

from app.core.jwt import create_access_token, verify_access_token


def test_create_access_token():
    token = create_access_token({"sub": "1"})

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


def test_verify_valid_token():
    token = create_access_token({"sub": "1"})

    payload = verify_access_token(token)

    assert payload["sub"] == "1"
    assert "exp" in payload


def test_verify_tampered_token():
    token = create_access_token({"sub": "1"})

    parts = token.split(".")
    tampered_token = parts[0] + "." + parts[1] + "x." + parts[2]

    with pytest.raises(ValueError, match="Invalid or expired token"):
        verify_access_token(tampered_token)


def test_verify_invalid_token():
    with pytest.raises(ValueError, match="Invalid or expired token"):
        verify_access_token("invalid.token.value")