import csv
from pathlib import Path 

def read_csv(file_path: str) -> list[dict]:
    with open(file_path, mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        rows = []

        for row in reader:
            converted_row = {
                key: convert_value(value)
                for key, value in row.items()
            }

            rows.append(converted_row)

        return rows

def write_csv(file_path: str, rows: list[dict]) -> None:
    if not rows:
        return

    fieldnames = rows[0].keys()

    with open(file_path, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(rows)

def convert_value(value: str):
    try:
        return int(value)
    except ValueError:
        pass

    try:
        return float(value)
    except ValueError:
        pass

    return value