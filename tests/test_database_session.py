
from unittest.mock import Mock

from app.database import session as session_module


def test_get_db_yields_session(monkeypatch):
    mock_db = Mock()

    monkeypatch.setattr(
        session_module,
        "SessionLocal",
        lambda: mock_db,
    )

    generator = session_module.get_db()
    db = next(generator)

    assert db is mock_db

    try:
        next(generator)
    except StopIteration:
        pass

    mock_db.close.assert_called_once()


def test_get_db_closes_session_after_exception(monkeypatch):
    mock_db = Mock()

    monkeypatch.setattr(
        session_module,
        "SessionLocal",
        lambda: mock_db,
    )

    generator = session_module.get_db()
    next(generator)

    try:
        generator.throw(RuntimeError("Database operation failed"))
    except RuntimeError:
        pass

    mock_db.close.assert_called_once()
