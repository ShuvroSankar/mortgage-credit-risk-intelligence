import zipfile
import csv
import io
from collections import Counter

FILES = [
    ("sample_2010.zip", "sample_orig_2010.txt"),
    ("sample_2010.zip", "sample_perf_2010.txt"),
    ("sample_2026.zip", "sample_orig_2026.txt"),
    ("sample_2026.zip", "sample_perf_2026.txt"),
]

BASE = "data/raw/freddie_mac/"

for archive, filename in FILES:
    print("\n" + "=" * 75)
    print(f"FILE: {filename}")
    print("=" * 75)

    field_counts = Counter()
    blank_counts = Counter()
    rows = 0
    examples = []

    with zipfile.ZipFile(BASE + archive) as z:
        with z.open(filename) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig")
            reader = csv.reader(text, delimiter="|")

            for row in reader:
                if not row:
                    continue

                rows += 1
                field_counts[len(row)] += 1

                for i, value in enumerate(row):
                    if not value.strip():
                        blank_counts[i + 1] += 1

                if len(examples) < 2:
                    examples.append(row)

    print(f"Total records: {rows:,}")
    print(f"Field count distribution: {dict(field_counts)}")
    print("Blank values by column position:")

    for col, count in sorted(blank_counts.items()):
        print(f"  Column {col}: {count:,} ({count/rows:.2%})")

    print("\nSample records:")

    for record in examples:
        print(record)

print("\nSCHEMA AUDIT COMPLETED")
