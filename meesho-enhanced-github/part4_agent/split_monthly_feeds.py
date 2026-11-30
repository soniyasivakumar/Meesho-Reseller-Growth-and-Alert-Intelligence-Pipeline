import csv
from pathlib import Path

src = Path("part1_sql/output/monthly_category_revenue.csv")
out = Path("part4_agent/tmp_feeds")
out.mkdir(parents=True, exist_ok=True)

with src.open(newline="") as f:
    rows = list(csv.DictReader(f))

for month in ["April", "May", "June"]:
    with (out / f"{month}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["month", "category", "revenue", "n_orders"]
        )
        writer.writeheader()
        writer.writerows(row for row in rows if row["month"] == month)

print("Created monthly feeds in part4_agent/tmp_feeds/")
