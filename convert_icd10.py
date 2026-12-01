
import csv
import re
from pathlib import Path

source = Path(
    r"C:\Users\Digital Zone\Documents\Downloads\icd10cm-code-descriptions-2027\icd10cm-codes-2027.txt"
)

destination = Path("data/icd10/icd10cm_2027_all.csv")

records = []

for line in source.read_text(encoding="utf-8").splitlines():
    parts = line.strip().split(maxsplit=1)

    if len(parts) != 2:
        continue

    code, description = parts

    if not re.fullmatch(r"[A-Z][0-9A-Z]{2,6}", code):
        continue

    if len(code) > 3:
        code = code[:3] + "." + code[3:]

    records.append({
        "code": code,
        "description": description
    })

with destination.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["code", "description"]
    )
    writer.writeheader()
    writer.writerows(records)

print("Total converted codes:", len(records))
print("Saved to:", destination)
print("First 5 records:", records[:5])
