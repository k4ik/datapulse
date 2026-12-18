from app.core.security import hash_password, verify_password


def test_verify_correct_password():
    password = "MyPassword123"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_verify_incorrect_password():
    password = "MyPassword123"

    hashed = hash_password(password)

    assert verify_password("WrongPassword123", hashed) is False


def test_same_password_produces_different_hashes():
    password = "MyPassword123"

    hash_1 = hash_password(password)
    hash_2 = hash_password(password)

    assert hash_1 != hash_2