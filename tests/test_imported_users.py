from app.services.imported_user_service import save_imported_users
from app.models.imported_user import ImportedUser
from app.processors.importer import import_users_to_db
import pytest

from app.processors.exporter import export_imported_users
from app.processors.csv_processor import read_csv
from app.processors.excel_processor import read_excel


def test_save_imported_users(db_session):
    records = [
        {"name": "Alice", "email": "alice@example.com", "age": 25},
        {"name": "Bob", "email": "bob@example.com", "age": 30},
    ]

    result = save_imported_users(db_session, records)

    assert result == {"imported": 2, "skipped": 0}

    users = db_session.query(ImportedUser).all()

    assert len(users) == 2
    assert users[0].name == "Alice"
    assert users[1].name == "Bob"


def test_skip_existing_and_duplicate_emails(db_session):
    db_session.add(
        ImportedUser(
            name="Existing Alice",
            email="alice@example.com",
            age=25,
        )
    )
    db_session.commit()

    records = [
        {"name": "Alice", "email": "alice@example.com", "age": 25},
        {"name": "Alice Duplicate", "email": "alice@example.com", "age": 26},
        {"name": "Bob", "email": "bob@example.com", "age": 30},
    ]

    result = save_imported_users(db_session, records)

    assert result == {"imported": 1, "skipped": 2}
    assert db_session.query(ImportedUser).count() == 2

def test_import_csv_to_database(db_session, tmp_path):
    csv_file = tmp_path / "users.csv"

    csv_file.write_text(
        "name,email,age\n"
        "Alice,alice@example.com,25\n"
        "Bob,bob@example.com,30\n"
        "Invalid,,not-a-number\n",
        encoding="utf-8",
    )

    result = import_users_to_db(str(csv_file), db_session)

    assert result["imported"] == 2
    assert result["skipped"] == 0
    assert result["rejected"] == 1
    assert len(result["errors"]) == 1

@pytest.mark.parametrize(
    "extension, reader",
    [
        (".csv", read_csv),
        (".xlsx", read_excel),
    ],
)
def test_export_imported_users(db_session, tmp_path, extension, reader):
    db_session.add_all([
        ImportedUser(name="Alice", email="alice@example.com", age=25),
        ImportedUser(name="Bob", email="bob@example.com", age=30),
    ])
    db_session.commit()

    file_path = tmp_path / f"users{extension}"

    exported_count = export_imported_users(db_session, str(file_path))
    exported_records = reader(str(file_path))

    assert exported_count == 2
    assert len(exported_records) == 2
    assert exported_records[0]["name"] == "Alice"
    assert exported_records[1]["email"] == "bob@example.com"