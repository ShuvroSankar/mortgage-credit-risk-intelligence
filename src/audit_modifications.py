
import csv
import zipfile
from collections import Counter

BASE = "data/raw/freddie_mac"

print(
    f"{'YEAR':<8}"
    f"{'LOANS':>10}"
    f"{'EVER MOD':>12}"
    f"{'MOD Y':>10}"
    f"{'MOD P':>10}"
    f"{'UNMODIFIED':>14}"
    f"{'UNMOD ALL12':>14}"
    f"{'UNMOD 90+':>12}"
)
print("-" * 100)

for year in range(2010, 2027):

    with zipfile.ZipFile(f"{BASE}/sample_{year}.zip") as archive:

        loans = {}

        with archive.open(f"sample_perf_{year}.txt") as file:
            reader = csv.reader(
                (line.decode("utf-8") for line in file),
                delimiter="|"
            )

            for row in reader:
                loan_id = row[0].strip()
                age_text = row[4].strip()
                mod_flag = row[7].strip()
                status = row[3].strip()

                if not age_text.isdigit():
                    continue

                age = int(age_text)

                if loan_id not in loans:
                    loans[loan_id] = {
                        "ages": set(),
                        "modified": False,
                        "mod_y": False,
                        "mod_p": False,
                        "unmod_90plus": False,
                    }

                data = loans[loan_id]
                data["ages"].add(age)

                if mod_flag in {"Y", "P"}:
                    data["modified"] = True

                if mod_flag == "Y":
                    data["mod_y"] = True

                if mod_flag == "P":
                    data["mod_p"] = True

                # Only count delinquency while the loan is not flagged
                # as modified. This is diagnostic, not final labelling.
                if (
                    1 <= age <= 12
                    and not data["modified"]
                    and status.isdigit()
                    and int(status) >= 3
                ):
                    data["unmod_90plus"] = True

    counts = Counter()

    for data in loans.values():
        counts["loans"] += 1

        if data["modified"]:
            counts["modified"] += 1
        else:
            counts["unmodified"] += 1

            if all(age in data["ages"] for age in range(1, 13)):
                counts["unmod_all12"] += 1

            if data["unmod_90plus"]:
                counts["unmod_90plus"] += 1

        if data["mod_y"]:
            counts["mod_y"] += 1

        if data["mod_p"]:
            counts["mod_p"] += 1

    print(
        f"{year:<8}"
        f"{counts['loans']:>10,}"
        f"{counts['modified']:>12,}"
        f"{counts['mod_y']:>10,}"
        f"{counts['mod_p']:>10,}"
        f"{counts['unmodified']:>14,}"
        f"{counts['unmod_all12']:>14,}"
        f"{counts['unmod_90plus']:>12,}"
    )

