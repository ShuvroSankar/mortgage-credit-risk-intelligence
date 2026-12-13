
import csv
import zipfile
from collections import Counter

BASE = "data/raw/freddie_mac"


def add_months(yyyymm, months):
    year = yyyymm // 100
    month = yyyymm % 100
    total = year * 12 + month - 1 + months
    new_year, new_month = divmod(total, 12)
    return new_year * 100 + new_month + 1


print(
    f"{'YEAR':<8}"
    f"{'MATCHED':>10}"
    f"{'90+ DPD':>11}"
    f"{'REO ACQ':>10}"
    f"{'PREPAID':>10}"
    f"{'3RD PARTY':>12}"
    f"{'SHORT SALE':>12}"
    f"{'REO DISP':>11}"
    f"{'12 ROWS':>10}"
)
print("-" * 94)

for year in range(2010, 2027):
    archive_path = f"{BASE}/sample_{year}.zip"

    with zipfile.ZipFile(archive_path) as archive:
        first_payment = {}

        with archive.open(f"sample_orig_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )
            for row in reader:
                loan_id = row[19].strip()
                date = row[1].strip()

                if date.isdigit() and len(date) == 6:
                    first_payment[loan_id] = int(date)

        # One summary per loan
        loans = {}

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()

                if loan_id not in first_payment:
                    continue

                period = row[1].strip()
                if not period.isdigit() or len(period) != 6:
                    continue

                period = int(period)
                start = first_payment[loan_id]
                end = add_months(start, 11)

                if loan_id not in loans:
                    loans[loan_id] = {
                        "months": set(),
                        "default": False,
                        "reo_acq": False,
                        "zero_codes": set(),
                    }

                # Only evaluate events in the first 12 payment months
                if start <= period <= end:
                    loans[loan_id]["months"].add(period)

                    status = row[3].strip()

                    if status.isdigit() and int(status) >= 3:
                        loans[loan_id]["default"] = True

                    if status == "RA":
                        loans[loan_id]["reo_acq"] = True

                # Zero Balance Code is reported in the termination month.
                # Use its effective date to place the event in the window.
                zero_code = row[8].strip()
                effective_date = row[9].strip()

                if (
                    zero_code
                    and effective_date.isdigit()
                    and len(effective_date) == 6
                ):
                    effective_date = int(effective_date)

                    if start <= effective_date <= end:
                        loans[loan_id]["zero_codes"].add(zero_code)

    counts = Counter()

    for data in loans.values():
        counts["matched"] += 1

        if data["default"]:
            counts["default"] += 1

        if data["reo_acq"]:
            counts["reo_acq"] += 1

        if len(data["months"]) == 12:
            counts["12_rows"] += 1

        for code in data["zero_codes"]:
            counts[code] += 1

    print(
        f"{year:<8}"
        f"{counts['matched']:>10,}"
        f"{counts['default']:>11,}"
        f"{counts['reo_acq']:>10,}"
        f"{counts['01']:>10,}"
        f"{counts['02']:>12,}"
        f"{counts['03']:>12,}"
        f"{counts['09']:>11,}"
        f"{counts['12_rows']:>10,}"
    )

