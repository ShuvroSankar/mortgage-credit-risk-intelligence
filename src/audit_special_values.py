
import csv
import zipfile
from collections import Counter

FILES = {
    "2010": "data/raw/freddie_mac/sample_2010.zip",
    "2026": "data/raw/freddie_mac/sample_2026.zip",
}

CHECKS = {
    "orig": {
        1: ["9999", "0000"],
        5: [""],
        6: ["999"],
        9: ["999"],
        10: ["999"],
        12: ["999"],
        23: ["99"],
        31: ["9999"],
    },
    "perf": {
        4: ["XX", "RA"],
        5: ["999"],
        9: ["01", "02", "03", "09", "96"],
        26: ["999"],
    },
}

for year, archive_path in FILES.items():
    print(f"\n{'=' * 75}\nVINTAGE {year}\n{'=' * 75}")

    with zipfile.ZipFile(archive_path) as archive:
        for file_type, fields in CHECKS.items():

            filename = (
                f"sample_orig_{year}.txt"
                if file_type == "orig"
                else f"sample_perf_{year}.txt"
            )

            counters = {
                position: Counter()
                for position in fields
            }

            totals = Counter()

            with archive.open(filename) as file:
                reader = csv.reader(
                    (line.decode("utf-8") for line in file),
                    delimiter="|"
                )

                for row in reader:
                    for position, values in fields.items():
                        value = row[position - 1].strip()
                        totals[position] += 1

                        if value in values:
                            counters[position][value] += 1

            print(f"\n{filename}")

            for position, values in fields.items():
                print(f"\nColumn {position}")

                for value in values:
                    count = counters[position][value]
                    percentage = count / totals[position] * 100

                    print(
                        f"  {value if value else '<BLANK>'}: "
                        f"{count:,} ({percentage:.2f}%)"
                    )

