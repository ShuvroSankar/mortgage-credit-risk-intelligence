
from openpyxl import load_workbook

path = "data/raw/freddie_mac/file_layout.xlsx"

workbook = load_workbook(path, read_only=True, data_only=True)

for sheet in workbook.worksheets:
    print("\n" + "=" * 110)
    print(f"SHEET: {sheet.title}")
    print("=" * 110)

    for row in sheet.iter_rows(values_only=True):
        values = [str(v).strip() if v is not None else "" for v in row]

        # Ignore completely empty rows
        if not any(values):
            continue

        print(" | ".join(values))

workbook.close()

