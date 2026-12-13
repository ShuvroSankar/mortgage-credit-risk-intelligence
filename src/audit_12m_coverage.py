
import csv
import zipfile

BASE = "data/raw/freddie_mac"


def add_months(yyyymm, months):
    """Add calendar months to a YYYYMM value."""
    year = yyyymm // 100
    month = yyyymm % 100

    total = year * 12 + (month - 1) + months
    new_year, new_month = divmod(total, 12)

    return new_year * 100 + new_month + 1


print(
    f"{'YEAR':<8}"
    f"{'ORIG':>10}"
    f"{'MATCHED':>10}"
    f"{'12M REACHED':>14}"
    f"{'NO 12M':>10}"
    f"{'START LATE':>13}"
    f"{'AVG 12M ROWS':>15}"
)
print("-" * 80)

for year in range(2010, 2027):
    archive_path = f"{BASE}/sample_{year}.zip"

    with zipfile.ZipFile(archive_path) as archive:

        # Loan ID -> First Payment Date
        first_payment = {}

        with archive.open(f"sample_orig_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[19].strip()
                payment_date = row[1].strip()

                if payment_date.isdigit() and len(payment_date) == 6:
                    first_payment[loan_id] = int(payment_date)

        # Loan ID -> [earliest period, latest period, rows in first 12 months]
        history = {}

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()
                period = row[1].strip()

                if not period.isdigit() or len(period) != 6:
                    continue

                period = int(period)

                if loan_id not in history:
                    history[loan_id] = [period, period, 0]
                else:
                    history[loan_id][0] = min(
                        history[loan_id][0], period
                    )
                    history[loan_id][1] = max(
                        history[loan_id][1], period
                    )

                if loan_id in first_payment:
                    start = first_payment[loan_id]
                    end = add_months(start, 11)

                    if start <= period <= end:
                        history[loan_id][2] += 1

    matched = 0
    reached_12m = 0
    starts_late = 0
    total_12m_rows = 0

    for loan_id, (min_period, max_period, rows_12m) in history.items():
        if loan_id not in first_payment:
            continue

        matched += 1
        start = first_payment[loan_id]
        end = add_months(start, 11)

        if min_period > start:
            starts_late += 1

        if max_period >= end:
            reached_12m += 1

        total_12m_rows += rows_12m

    no_12m = matched - reached_12m
    avg_rows = total_12m_rows / matched if matched else 0

    print(
        f"{year:<8}"
        f"{len(first_payment):>10,}"
        f"{matched:>10,}"
        f"{reached_12m:>14,}"
        f"{no_12m:>10,}"
        f"{starts_late:>13,}"
        f"{avg_rows:>15.2f}"
    )

