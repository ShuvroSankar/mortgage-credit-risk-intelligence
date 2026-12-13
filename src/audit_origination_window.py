
import csv
import zipfile
from collections import defaultdict

BASE = "data/raw/freddie_mac"


def add_months(yyyymm, months):
    year = yyyymm // 100
    month = yyyymm % 100
    total = year * 12 + month - 1 + months
    new_year, new_month = divmod(total, 12)
    return new_year * 100 + new_month + 1


print(
    f"{'YEAR':<8}"
    f"{'LOANS':>9}"
    f"{'FULL 12':>10}"
    f"{'MOD IN 12':>11}"
    f"{'MOD LATER':>12}"
    f"{'90+ UNMOD':>12}"
    f"{'REO UNMOD':>12}"
    f"{'PREPAID':>10}"
    f"{'INCOMPLETE':>12}"
)
print("-" * 100)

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
            "ages": set(),
            "mod_in_window": False,
            "mod_later": False,
            "90plus": False,
            "reo": False,
            "prepaid": False,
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
                age_text = row[4].strip()

                if not period_text.isdigit() or not age_text.isdigit():
                    continue

                period = int(period_text)
                age = int(age_text)

                start = first_payment[loan_id]
                end = add_months(start, 11)

                data = loans[loan_id]

                # Original first 12 calendar months.
                in_window = start <= period <= end

                if in_window:
                    if 1 <= age <= 12:
                        data["ages"].add(age)

                    mod_flag = row[7].strip()

                    if mod_flag == "Y":
                        data["mod_in_window"] = True

                    status = row[3].strip()

                    if status.isdigit() and int(status) >= 3:
                        data["90plus"] = True

                    if status == "RA":
                        data["reo"] = True

                    zero_code = row[8].strip()
                    effective_date = row[9].strip()

                    if (
                        zero_code == "01"
                        and effective_date.isdigit()
                        and start <= int(effective_date) <= end
                    ):
                        data["prepaid"] = True

                elif period > end and row[7].strip() == "Y":
                    data["mod_later"] = True

    counts = defaultdict(int)

    for data in loans.values():
        counts["loans"] += 1

        if len(data["ages"]) == 12:
            counts["full12"] += 1
        else:
            counts["incomplete"] += 1

        if data["mod_in_window"]:
            counts["mod_in_window"] += 1
        elif data["mod_later"]:
            counts["mod_later"] += 1
        else:
            if data["90plus"]:
                counts["90plus"] += 1

            if data["reo"]:
                counts["reo"] += 1

        if data["prepaid"]:
            counts["prepaid"] += 1

    print(
        f"{year:<8}"
        f"{counts['loans']:>9,}"
        f"{counts['full12']:>10,}"
        f"{counts['mod_in_window']:>11,}"
        f"{counts['mod_later']:>12,}"
        f"{counts['90plus']:>12,}"
        f"{counts['reo']:>12,}"
        f"{counts['prepaid']:>10,}"
        f"{counts['incomplete']:>12,}"
    )

