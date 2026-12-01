
import csv
from pathlib import Path

SOURCE = Path("data/icd10/icd10cm_2027_all.csv")
DESTINATION = Path("data/icd10/icd10_subset.csv")

REQUIRED_CODES = {
    "E11.9",
    "R51.9",
    "R05.9",
    "R10.9",
    "R53.83",
}

EXCLUDED_WORDS = (
    "pregnancy",
    "pregnant",
    "childbirth",
    "puerperium",
    "newborn",
    "neonatal",
    "fetus",
    "infant",
    "pathological fracture",
    "stress fracture",
    "fatigue fracture",
    "osteoporotic fracture",
)

CATEGORY_RULES = {
    "blood_pressure": {
        "prefixes": ("I10",),
        "keywords": ("hypertension",),
        "limit": 20,
    },
    "respiratory": {
        "prefixes": ("J18", "J20", "J21", "J40", "J41", "J42", "J45"),
        "keywords": ("pneumonia", "bronchitis", "asthma"),
        "limit": 25,
    },
    "infections": {
        "prefixes": ("J09", "J10", "J11", "U07"),
        "keywords": ("influenza", "covid-19", "coronavirus disease"),
        "limit": 20,
    },
    "pain": {
        "prefixes": ("R07", "R10", "R51", "M54"),
        "keywords": ("chest pain", "abdominal pain", "headache", "back pain"),
        "limit": 25,
    },
    "general_symptoms": {
        "prefixes": ("R11", "R42", "R50", "R53"),
        "keywords": ("nausea", "vomiting", "dizziness", "fever", "fatigue"),
        "limit": 25,
    },
}

# Fracture groups use description keywords to avoid selecting
# only one body part from a broad ICD code family.
FRACTURE_GROUPS = {
    "S42": ("clavicle", "scapula", "humerus"),
    "S52": ("radius", "ulna", "forearm"),
    "S72": ("femur", "thigh"),
    "S82": ("ankle", "malleolus", "tibia", "fibula"),
    "S92": ("foot", "toe", "calcaneus", "metatarsal"),
}

FRACTURE_LIMIT_PER_GROUP = 7


def is_excluded(description):
    description = description.lower()
    return any(word in description for word in EXCLUDED_WORDS)


def is_initial_closed_fracture(description):
    description = description.lower()

    return (
        "fracture" in description
        and "initial encounter" in description
        and "closed fracture" in description
    )


def add_required_codes(records, selected):
    for row in records:
        if row["code"] in REQUIRED_CODES:
            selected[row["code"]] = row


def add_category_codes(records, selected, category, rule):
    count = 0

    for row in records:
        code = row["code"]
        description = row["description"].lower()

        if code in selected:
            continue

        if is_excluded(description):
            continue

        if not code.startswith(rule["prefixes"]):
            continue

        if not any(word in description for word in rule["keywords"]):
            continue

        selected[code] = row
        count += 1

        if count >= rule["limit"]:
            break

    return count


def add_fracture_codes(records, selected):
    group_counts = {}

    for prefix, keywords in FRACTURE_GROUPS.items():
        count = 0

        for row in records:
            code = row["code"]
            description = row["description"].lower()

            if code in selected:
                continue

            if not code.startswith(prefix):
                continue

            if is_excluded(description):
                continue

            if not is_initial_closed_fracture(description):
                continue

            if not any(word in description for word in keywords):
                continue

            # Avoid kneecap fractures being selected as ankle fractures.
            if prefix == "S82" and "patella" in description:
                continue

            selected[code] = row
            count += 1

            if count >= FRACTURE_LIMIT_PER_GROUP:
                break

        group_counts[prefix] = count

    return group_counts


def main():
    if not SOURCE.exists():
        print("ERROR: Source CSV not found:", SOURCE)
        return

    with SOURCE.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:
        records = list(csv.DictReader(file))

    selected = {}

    # Preserve the original five test codes.
    add_required_codes(records, selected)

    # Keep uncomplicated Type 2 diabetes only.
    for row in records:
        if row["code"] == "E11.9":
            selected[row["code"]] = row
            break

    category_counts = {}

    for category, rule in CATEGORY_RULES.items():
        category_counts[category] = add_category_codes(
            records,
            selected,
            category,
            rule
        )

    fracture_counts = add_fracture_codes(records, selected)

    final_records = sorted(
        selected.values(),
        key=lambda row: row["code"]
    )

    DESTINATION.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with DESTINATION.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["code", "description"]
        )
        writer.writeheader()
        writer.writerows(final_records)

    final_codes = {row["code"] for row in final_records}

    print("\nDataset created successfully!")
    print("Total codes:", len(final_records))
    print("Unique codes:", len(final_codes))

    print("\nCategory selections:")
    for category, count in category_counts.items():
        print(f"{category}: {count}")

    print("\nFracture group selections:")
    for prefix, count in fracture_counts.items():
        print(f"{prefix}: {count}")

    print("\nRequired code verification:")
    for code in sorted(REQUIRED_CODES):
        status = "FOUND" if code in final_codes else "MISSING"
        print(code, status)

    print("\nSaved to:", DESTINATION)


if __name__ == "__main__":
    main()
