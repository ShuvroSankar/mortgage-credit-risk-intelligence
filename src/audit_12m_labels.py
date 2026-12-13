
import csv
import zipfile

BASE = "data/raw/freddie_mac"

CREDIT_TERMINATION_CODES = {"02", "03", "09"}
ADMIN_CODES = {"15", "16", "96"}


def add_months(yyyymm, months):
    year = yyyymm // 100
    month = yyyymm % 100
    total = year * 12 + month - 1 + months
    new_year, new_month = divmod(total, 12)
    return new_year * 100 + new_month + 1


print(
    f"{'YEAR':<8}"
    f"{'LOANS':>9}"
    f"{'90+':>8}"
    f"{'REO ACQ':>9}"
    f"{'ZB CREDIT':>11}"
    f"{'ANY CREDIT':>12}"
    f"{'PREPAID':>10}"
    f"{'ADMIN EXIT':>12}"
    f"{'FULL 12M':>11}"
    f"{'CENSORED':>10}"
)
print("-" * 108)

for year in range(2010, 2027):
    with zipfile.ZipFile(f"{BASE}/sample_{year}.zip") as archive:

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
                        "90plus": False,
                        "reo_acq": False,
                        "zb_credit": False,
                        "prepaid": False,
                        "admin_exit": False,
                    }

                data = loans[loan_id]

                # Evaluate delinquency status within the 12-month window.
                if start <= period <= end:
                    data["months"].add(period)

                    status = row[3].strip()

                    if status.isdigit() and int(status) >= 3:
                        data["90plus"] = True

                    if status in {"RA", "R"}:
                        data["reo_acq"] = True

                # Evaluate termination events using their effective date.
                zero_code = row[8].strip()
                effective_date = row[9].strip()

                if (
                    zero_code
                    and effective_date.isdigit()
                    and len(effective_date) == 6
                ):
                    effective_date = int(effective_date)

                    if start <= effective_date <= end:
                        if zero_code in CREDIT_TERMINATION_CODES:
                            data["zb_credit"] = True

                        elif zero_code == "01":
                            data["prepaid"] = True

                        elif zero_code in ADMIN_CODES:
                            data["admin_exit"] = True

    counts = {
        "loans": len(loans),
        "90plus": 0,
        "reo_acq": 0,
        "zb_credit": 0,
        "any_credit": 0,
        "prepaid": 0,
        "admin_exit": 0,
        "full12": 0,
        "censored": 0,
    }

    for data in loans.values():
        credit_event = (
            data["90plus"]
            or data["reo_acq"]
            or data["zb_credit"]
        )

        if data["90plus"]:
            counts["90plus"] += 1

        if data["reo_acq"]:
            counts["reo_acq"] += 1

        if data["zb_credit"]:
            counts["zb_credit"] += 1

        if credit_event:
            counts["any_credit"] += 1

        if data["prepaid"]:
            counts["prepaid"] += 1

        if data["admin_exit"]:
            counts["admin_exit"] += 1

        if len(data["months"]) == 12:
            counts["full12"] += 1

        # No observed credit event, payoff, administrative exit,
        # or complete 12-month monthly history.
        if (
            not credit_event
            and not data["prepaid"]
            and not data["admin_exit"]
            and len(data["months"]) < 12
        ):
            counts["censored"] += 1

    print(
        f"{year:<8}"
        f"{counts['loans']:>9,}"
        f"{counts['90plus']:>8,}"
        f"{counts['reo_acq']:>9,}"
        f"{counts['zb_credit']:>11,}"
        f"{counts['any_credit']:>12,}"
        f"{counts['prepaid']:>10,}"
        f"{counts['admin_exit']:>12,}"
        f"{counts['full12']:>11,}"
        f"{counts['censored']:>10,}"
    )

