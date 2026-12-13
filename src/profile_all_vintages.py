
import csv
import zipfile
from collections import Counter

BASE = "data/raw/freddie_mac"

print(
    f"{'YEAR':<8}"
    f"{'ORIG LOANS':>12}"
    f"{'PERF LOANS':>12}"
    f"{'PERF ROWS':>14}"
    f"{'MATCHED':>12}"
    f"{'AVG HIST':>12}"
    f"{'MIN AGE':>10}"
    f"{'MAX AGE':>10}"
    f"{'FIRST PERIOD':>15}"
    f"{'LAST PERIOD':>14}"
)

print("-" * 121)

for year in range(2010, 2027):
    archive_path = f"{BASE}/sample_{year}.zip"

    with zipfile.ZipFile(archive_path) as archive:
        orig_ids = set()

        with archive.open(f"sample_orig_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                orig_ids.add(row[19].strip())

        loan_history = Counter()
        ages = []
        periods = []

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()
                period = row[1].strip()
                age = row[4].strip()

                loan_history[loan_id] += 1
                periods.append(period)

                if age.isdigit():
                    ages.append(int(age))

    perf_ids = set(loan_history)
    matched = orig_ids & perf_ids
    total_rows = sum(loan_history.values())
    average_history = total_rows / len(perf_ids)

    print(
        f"{year:<8}"
        f"{len(orig_ids):>12,}"
        f"{len(perf_ids):>12,}"
        f"{total_rows:>14,}"
        f"{len(matched):>12,}"
        f"{average_history:>12.2f}"
        f"{min(ages):>10}"
        f"{max(ages):>10}"
        f"{min(periods):>15}"
        f"{max(periods):>14}"
    )

