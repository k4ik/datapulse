from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.imported_user import ImportedUser
from app.processors.csv_processor import write_csv
from app.processors.excel_processor import write_excel


def export_imported_users(db: Session, file_path: str) -> int:
    users = db.scalars(
        select(ImportedUser).order_by(ImportedUser.id)
    ).all()

    rows = [
        {
            "name": user.name,
            "email": user.email,
            "age": user.age,
        }
        for user in users
    ]

    if file_path.lower().endswith(".csv"):
        write_csv(file_path, rows)
    elif file_path.lower().endswith(".xlsx"):
        write_excel(file_path, rows)
    else:
        raise ValueError("Unsupported export format")

    return len(rows)