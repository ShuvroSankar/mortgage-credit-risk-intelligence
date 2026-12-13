
import csv
import zipfile
from collections import defaultdict

BASE = "data/raw/freddie_mac"

CREDIT_CODES = {"02", "03", "09"}
ADMIN_CODES = {"15", "16", "96"}


def add_months(yyyymm, months):
    year, month = divmod(yyyymm, 100)
    total = year * 12 + month - 1 + months
    new_year, new_month = divmod(total, 12)
    return new_year * 100 + new_month + 1


print(
    f"{'YEAR':<7}"
    f"{'LOANS':>9}"
    f"{'FULL CAL':>10}"
    f"{'MOD Y':>9}"
    f"{'90+':>8}"
    f"{'REO':>7}"
    f"{'ZB CREDIT':>11}"
    f"{'PREPAID':>10}"
    f"{'ADMIN':>8}"
    f"{'NO EVENT':>10}"
)
print("-" * 99)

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

        loans = defaultdict(lambda: {
            "periods": set(),
            "mod_y": False,
            "90plus": False,
            "reo": False,
            "zb_credit": False,
            "prepaid": False,
            "admin": False,
        })

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()

                if loan_id not in first_payment:
                    continue

                period_text = row[1].strip()

                if not period_text.isdigit() or len(period_text) != 6:
                    continue

                period = int(period_text)
                start = first_payment[loan_id]
                end = add_months(start, 11)

                data = loans[loan_id]

                if start <= period <= end:
                    data["periods"].add(period)

                    if row[7].strip() == "Y":
                        data["mod_y"] = True

                    status = row[3].strip()

                    if status.isdigit() and int(status) >= 3:
                        data["90plus"] = True

                    if status == "RA":
                        data["reo"] = True

                zero_code = row[8].strip()
                effective_date = row[9].strip()

                if (
                    zero_code
                    and effective_date.isdigit()
                    and len(effective_date) == 6
                ):
                    event_period = int(effective_date)

                    if start <= event_period <= end:
                        if zero_code in CREDIT_CODES:
                            data["zb_credit"] = True
                        elif zero_code == "01":
                            data["prepaid"] = True
                        elif zero_code in ADMIN_CODES:
                            data["admin"] = True

    counts = defaultdict(int)

    for data in loans.values():
        counts["loans"] += 1

        if len(data["periods"]) == 12:
            counts["full_cal"] += 1

        for key in (
            "mod_y", "90plus", "reo",
            "zb_credit", "prepaid", "admin"
        ):
            if data[key]:
                counts[key] += 1

        has_event = (
            data["90plus"]
            or data["reo"]
            or data["zb_credit"]
            or data["prepaid"]
            or data["admin"]
        )

        if not has_event and len(data["periods"]) < 12:
            counts["no_event"] += 1

    print(
        f"{year:<7}"
        f"{counts['loans']:>9,}"
        f"{counts['full_cal']:>10,}"
        f"{counts['mod_y']:>9,}"
        f"{counts['90plus']:>8,}"
        f"{counts['reo']:>7,}"
        f"{counts['zb_credit']:>11,}"
        f"{counts['prepaid']:>10,}"
        f"{counts['admin']:>8,}"
        f"{counts['no_event']:>10,}"
    )

