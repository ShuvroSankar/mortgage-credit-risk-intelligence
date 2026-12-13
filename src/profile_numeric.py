
import csv
import zipfile
from collections import Counter

FILES = {
    "2010": "data/raw/freddie_mac/sample_2010.zip",
    "2026": "data/raw/freddie_mac/sample_2026.zip",
}

FIELDS = {
    "orig": {
        1: "Classic FICO",
        5: "MSA",
        6: "Mortgage Insurance Percentage",
        7: "Number of Units",
        9: "Original CLTV",
        10: "Original DTI",
        11: "Original UPB",
        12: "Original LTV",
        13: "Original Interest Rate",
        22: "Original Loan Term",
        23: "Number of Borrowers",
        31: "VantageScore",
    },
    "perf": {
        3: "Current Actual UPB",
        5: "Loan Age",
        6: "Remaining Months to Maturity",
        11: "Current Interest Rate",
        12: "Current Non-Interest Bearing UPB",
        26: "Estimated LTV",
    },
}

for year, archive_path in FILES.items():
    print("\n" + "=" * 85)
    print(f"VINTAGE: {year}")
    print("=" * 85)

    with zipfile.ZipFile(archive_path) as archive:

        for file_type, fields in FIELDS.items():

            filename = (
                f"sample_orig_{year}.txt"
                if file_type == "orig"
                else f"sample_perf_{year}.txt"
            )

            print(f"\nFILE: {filename}")

            counts = {
                position: Counter()
                for position in fields
            }

            with archive.open(filename) as file:
                reader = csv.reader(
                    (line.decode("utf-8") for line in file),
                    delimiter="|"
                )

                for row in reader:
                    for position in fields:
                        value = row[position - 1].strip()
                        counts[position][
                            value if value else "<BLANK>"
                        ] += 1

            for position, name in fields.items():
                print(f"\nColumn {position}: {name}")

                for value, count in counts[position].most_common(12):
                    print(f"  {value!r}: {count:,}")

