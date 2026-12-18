from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.imported_user import ImportedUser

def save_imported_users(db: Session, records: list[dict]) -> dict:
    if not records:
        return {"imported": 0, "skipped": 0}

    emails = [record["email"] for record in records]

    existing_emails = set(
        db.scalars(
            select(ImportedUser.email).where(
                ImportedUser.email.in_(emails)
            )
        ).all()
    )

    new_users = []
    seen_emails = set(existing_emails)

    for record in records:
        email = record["email"]

        if email in seen_emails:
            continue

        new_users.append(ImportedUser(**record))
        seen_emails.add(email)

    db.add_all(new_users)
    db.commit()

    return {
        "imported": len(new_users),
        "skipped": len(records) - len(new_users),
    }