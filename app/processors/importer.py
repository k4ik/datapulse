from pathlib import Path
from app.processors.csv_processor import read_csv
from app.processors.excel_processor import read_excel
from app.processors.validators import validate_users
from app.services.imported_user_service import save_imported_users


def import_users(file_path: str) -> dict:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension == ".csv":
        rows = read_csv(str(path))
    elif extension == ".xlsx":
        rows = read_excel(str(path))
    else:
        raise ValueError("Unsupported file format")

    return validate_users(rows)

def import_users_to_db(file_path: str, db) -> dict:
    result = import_users(file_path)

    database_result = save_imported_users(
        db,
        result["valid"],
    )

    return {
        **database_result,
        "rejected": len(result["rejected"]),
        "errors": result["rejected"],
    }