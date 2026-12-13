
import csv
import zipfile
from collections import Counter, defaultdict

FILES = {
    "2010": "data/raw/freddie_mac/sample_2010.zip",
    "2026": "data/raw/freddie_mac/sample_2026.zip",
}


def read_origination_ids(archive, year):
    filename = f"sample_orig_{year}.txt"
    loan_ids = set()

    with archive.open(filename) as file:
        reader = csv.reader(
            (line.decode("utf-8") for line in file),
            delimiter="|"
        )

        for row in reader:
            loan_ids.add(row[19].strip())

    return loan_ids


def profile_performance(archive, year):
    filename = f"sample_perf_{year}.txt"

    # loan_id -> summary of its observed performance history
    loans = {}

    delinquency_counts = Counter()
    zero_balance_counts = Counter()
    period_counts = Counter()
    loan_age_counts = Counter()

    total_rows = 0

    with archive.open(filename) as file:
        reader = csv.reader(
            (line.decode("utf-8") for line in file),
            delimiter="|"
        )

        for row in reader:
            total_rows += 1

            loan_id = row[0].strip()
            period = row[1].strip()
            delinquency = row[3].strip()
            loan_age = row[4].strip()
            zero_balance = row[8].strip()

            delinquency_counts[delinquency] += 1
            zero_balance_counts[zero_balance or "<BLANK>"] += 1
            period_counts[period] += 1

            if loan_age:
                loan_age_counts[loan_age] += 1

            if loan_id not in loans:
                loans[loan_id] = {
                    "rows": 0,
                    "first_period": period,
                    "last_period": period,
                    "min_age": None,
                    "max_age": None,
                }

            summary = loans[loan_id]
            summary["rows"] += 1

            summary["first_period"] = min(
                summary["first_period"], period
            )
            summary["last_period"] = max(
                summary["last_period"], period
            )

            if loan_age.isdigit():
                age = int(loan_age)

                if summary["min_age"] is None:
                    summary["min_age"] = age
                    summary["max_age"] = age
                else:
                    summary["min_age"] = min(
                        summary["min_age"], age
                    )
                    summary["max_age"] = max(
                        summary["max_age"], age
                    )

    return (
        total_rows,
        loans,
        delinquency_counts,
        zero_balance_counts,
        period_counts,
        loan_age_counts,
    )


for year, archive_path in FILES.items():
    print("\n" + "=" * 85)
    print(f"VINTAGE: {year}")
    print("=" * 85)

    with zipfile.ZipFile(archive_path) as archive:
        origination_ids = read_origination_ids(archive, year)

        (
            total_rows,
            performance_loans,
            delinquency_counts,
            zero_balance_counts,
            period_counts,
            loan_age_counts,
        ) = profile_performance(archive, year)

    performance_ids = set(performance_loans)

    matched = origination_ids & performance_ids
    unmatched = performance_ids - origination_ids
    origination_without_performance = origination_ids - performance_ids

    histories = [
        summary["rows"]
        for summary in performance_loans.values()
    ]

    print(f"\nORIGINATION LOANS: {len(origination_ids):,}")
    print(f"PERFORMANCE ROWS: {total_rows:,}")
    print(f"UNIQUE PERFORMANCE LOANS: {len(performance_ids):,}")
    print(f"MATCHED LOANS: {len(matched):,}")
    print(f"PERFORMANCE LOANS WITHOUT ORIGINATION: {len(unmatched):,}")
    print(
        "ORIGINATION LOANS WITHOUT PERFORMANCE: "
        f"{len(origination_without_performance):,}"
    )

    print("\nPERFORMANCE HISTORY LENGTH")
    print(f"  Minimum rows per loan: {min(histories):,}")
    print(f"  Maximum rows per loan: {max(histories):,}")
    print(f"  Average rows per loan: {sum(histories) / len(histories):.2f}")

    print("\nREPORTING PERIODS")
    print(f"  Earliest: {min(period_counts)}")
    print(f"  Latest: {max(period_counts)}")
    print(f"  Distinct periods: {len(period_counts):,}")

    print("\nLOAN AGE")
    print(f"  Minimum: {min(map(int, loan_age_counts))}")
    print(f"  Maximum: {max(map(int, loan_age_counts))}")

    print("\nDELINQUENCY STATUS COUNTS")
    for code, count in delinquency_counts.most_common():
        print(f"  {code or '<BLANK>'}: {count:,}")

    print("\nZERO BALANCE CODE COUNTS")
    for code, count in zero_balance_counts.most_common():
        print(f"  {code}: {count:,}")

    print("\nLOAN HISTORY LENGTH DISTRIBUTION")
    history_buckets = Counter(
        "1-12" if n <= 12 else
        "13-24" if n <= 24 else
        "25-60" if n <= 60 else
        "61-120" if n <= 120 else
        "121+"
        for n in histories
    )

    for bucket in ["1-12", "13-24", "25-60", "61-120", "121+"]:
        print(f"  {bucket} months: {history_buckets[bucket]:,}")

