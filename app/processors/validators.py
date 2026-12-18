def validate_user(row: dict) -> dict:
    name = str(row.get("name", "")).strip()
    email = str(row.get("email", "")).strip().lower()
    age = row.get("age")

    if not name:
        raise ValueError("Name is required")

    if not email or "@" not in email:
        raise ValueError("A valid email is required")

    try:
        age = int(age)
    except (ValueError, TypeError):
        raise ValueError("Age must be an integer")

    if not 1 <= age <= 120:
        raise ValueError("Age must be between 1 and 120")

    return {
        "name": name,
        "email": email,
        "age": age,
    }

def validate_users(rows: list[dict]) -> dict:
    valid_records = []
    rejected_records = []

    for index, row in enumerate(rows):
        try:
            valid_records.append(validate_user(row))
        except ValueError as error:
            rejected_records.append({
                "row": index + 1,
                "data": row,
                "error": str(error),
            })

    return {
        "valid": valid_records,
        "rejected": rejected_records,
    }