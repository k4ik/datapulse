from openpyxl import Workbook, load_workbook

def read_excel(file_path: str) -> list[dict]:
    workbook = load_workbook(file_path, read_only=True, data_only=True)
    worksheet = workbook.active

    rows = worksheet.iter_rows(values_only=True)

    headers = next(rows)

    data = []

    for row in rows:
        converted_row = dict(zip(headers, row))
        data.append(converted_row)

    workbook.close()

    return data

def write_excel(file_path: str, rows: list[dict]) -> None:
    if not rows:
        return

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Data"

    headers = list(rows[0].keys())
    worksheet.append(headers)

    for row in rows:
        worksheet.append(list(row.values()))

    workbook.save(file_path)