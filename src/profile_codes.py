
import csv
import zipfile
from collections import Counter

FILES = {
    "2010": "data/raw/freddie_mac/sample_2010.zip",
    "2026": "data/raw/freddie_mac/sample_2026.zip",
}

# One-based positions from Freddie Mac's file layout.
ORIGINATION_FIELDS = {
    3: "First Time Homebuyer Indicator",
    8: "Occupancy Status",
    14: "Channel",
    15: "Prepayment Penalty Indicator",
    16: "Amortization Type",
    18: "Property Type",
    21: "Loan Purpose",
    23: "Number of Borrowers",
    25: "Super Conforming Flag",
    27: "Special Eligibility Program",
    28: "HARP Indicator",
    29: "Property Valuation Method",
    30: "Interest Only Indicator",
}

PERFORMANCE_FIELDS = {
    4: "Current Loan Delinquency Status",
    8: "Modification Flag",
    9: "Zero Balance Code",
    24: "Interest Rate Step Indicator",
    25: "Payment Deferral Flag",
    29: "Delinquency Due to Disaster",
    30: "Borrower Assistance Plan",
    33: "Mortgage Insurance Cancellation Indicator",
}

def profile_file(archive_path, filename, fields):
    print(f"\nFILE: {filename}")
    print("-" * 85)

    counts = {position: Counter() for position in fields}

    with zipfile.ZipFile(archive_path) as archive:
        with archive.open(filename) as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                for position in fields:
                    value = row[position - 1].strip()
                    counts[position][value if value else "<BLANK>"] += 1

    for position, field_name in fields.items():
        print(f"\nColumn {position}: {field_name}")

        for value, count in counts[position].most_common(15):
            print(f"  {value!r}: {count:,}")


for year, archive_path in FILES.items():
    print("\n" + "=" * 85)
    print(f"VINTAGE: {year}")
    print("=" * 85)

    profile_file(
        archive_path,
        f"sample_orig_{year}.txt",
        ORIGINATION_FIELDS
    )

    profile_file(
        archive_path,
        f"sample_perf_{year}.txt",
        PERFORMANCE_FIELDS
    )

