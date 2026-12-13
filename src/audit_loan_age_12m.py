
import csv
import zipfile

BASE = "data/raw/freddie_mac"

CREDIT_TERMINATION_CODES = {"02", "03", "09"}

print(
    f"{'YEAR':<8}"
    f"{'LOANS':>9}"
    f"{'AGE 1':>9}"
    f"{'AGE 12+':>11}"
    f"{'ALL 12':>10}"
    f"{'START LATE':>13}"
    f"{'90+':>8}"
    f"{'REO ACQ':>10}"
    f"{'ZB CREDIT':>11}"
    f"{'PREPAID':>10}"
    f"{'DEFECT 96':>11}"
)
print("-" * 112)

for year in range(2010, 2027):

    with zipfile.ZipFile(f"{BASE}/sample_{year}.zip") as archive:

        loan_ages = {}
        events = {}

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()
                age_text = row[4].strip()

                if not age_text.isdigit():
                    continue

                age = int(age_text)

                if loan_id not in loan_ages:
                    loan_ages[loan_id] = set()

                loan_ages[loan_id].add(age)

                if loan_id not in events:
                    events[loan_id] = {
                        "90plus": False,
                        "reo": False,
                        "credit_termination": False,
                        "prepaid": False,
                        "defect96": False,
                    }

                # Evaluate delinquency in the first 12 scheduled payments.
                if 1 <= age <= 12:
                    status = row[3].strip()

                    if status.isdigit() and int(status) >= 3:
                        events[loan_id]["90plus"] = True

                    if status == "RA":
                        events[loan_id]["reo"] = True

                # Termination event recorded in this performance row.
                # Use Loan Age as a diagnostic for its timing.
                zero_code = row[8].strip()

                if 1 <= age <= 12:
                    if zero_code in CREDIT_TERMINATION_CODES:
                        events[loan_id]["credit_termination"] = True

                    elif zero_code == "01":
                        events[loan_id]["prepaid"] = True

                    elif zero_code == "96":
                        events[loan_id]["defect96"] = True

    age1 = 0
    age12plus = 0
    all12 = 0
    start_late = 0
    count_90plus = 0
    count_reo = 0
    count_credit = 0
    count_prepaid = 0
    count_defect = 0

    for loan_id, ages in loan_ages.items():

        if 1 in ages:
            age1 += 1

        if max(ages) >= 12:
            age12plus += 1

        if all(age in ages for age in range(1, 13)):
            all12 += 1

        if min(ages) > 1:
            start_late += 1

        event = events[loan_id]

        if event["90plus"]:
            count_90plus += 1

        if event["reo"]:
            count_reo += 1

        if event["credit_termination"]:
            count_credit += 1

        if event["prepaid"]:
            count_prepaid += 1

        if event["defect96"]:
            count_defect += 1

    print(
        f"{year:<8}"
        f"{len(loan_ages):>9,}"
        f"{age1:>9,}"
        f"{age12plus:>11,}"
        f"{all12:>10,}"
        f"{start_late:>13,}"
        f"{count_90plus:>8,}"
        f"{count_reo:>10,}"
        f"{count_credit:>11,}"
        f"{count_prepaid:>10,}"
        f"{count_defect:>11,}"
    )

