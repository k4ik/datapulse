
import pytest

from app.processors import importer


def test_import_users_file_not_found():
    with pytest.raises(FileNotFoundError, match="File not found"):
        importer.import_users("missing.csv")


def test_import_users_unsupported_format(tmp_path):
    file = tmp_path / "users.json"
    file.touch()

    with pytest.raises(ValueError, match="Unsupported file format"):
        importer.import_users(str(file))


@pytest.mark.parametrize(
    ("filename", "reader_name"),
    [
        ("users.CSV", "csv"),
        ("users.XLSX", "excel"),
    ],
)
def test_import_users_dispatches_reader(
    tmp_path, monkeypatch, filename, reader_name
):
    file = tmp_path / filename
    file.touch()

    rows = [{"name": "Alice", "email": "alice@example.com", "age": 25}]
    validated = {"valid": rows, "rejected": []}

    calls = []

    def fake_reader(path):
        calls.append(path)
        return rows

    monkeypatch.setattr(
        importer,
        "read_csv" if reader_name == "csv" else "read_excel",
        fake_reader,
    )
    monkeypatch.setattr(importer, "validate_users", lambda data: validated)

    result = importer.import_users(str(file))

    assert result == validated
    assert calls == [str(file)]


def test_import_users_to_db(monkeypatch):
    imported = {
        "valid": [{"name": "Alice", "email": "alice@example.com", "age": 25}],
        "rejected": [{"row": 2, "error": "Invalid age"}],
    }
    saved = {"inserted": 1, "skipped": 0}

    monkeypatch.setattr(importer, "import_users", lambda path: imported)

    def fake_save(db, records):
        assert db == "fake-db"
        assert records == imported["valid"]
        return saved

    monkeypatch.setattr(importer, "save_imported_users", fake_save)

    result = importer.import_users_to_db("users.csv", "fake-db")

    assert result == {
        "inserted": 1,
        "skipped": 0,
        "rejected": 1,
        "errors": imported["rejected"],
    }
