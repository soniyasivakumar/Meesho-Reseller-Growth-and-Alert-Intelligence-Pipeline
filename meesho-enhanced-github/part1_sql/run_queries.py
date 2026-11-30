import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "meesho_reseller.db"
OUT = ROOT / "part1_sql" / "output"
OUT.mkdir(parents=True, exist_ok=True)


def write_csv(path, headers, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


conn = sqlite3.connect(DB)
cur = conn.cursor()

cur.execute("""
    SELECT month, category,
           ROUND(SUM(quantity * unit_price), 2) AS revenue,
           COUNT(*) AS n_orders
    FROM orders
    GROUP BY month, category
    ORDER BY
        CASE month WHEN 'April' THEN 1 WHEN 'May' THEN 2 WHEN 'June' THEN 3 END,
        CASE category
            WHEN 'Ethnic Wear' THEN 1
            WHEN 'Western Wear' THEN 2
            WHEN 'Kids Wear' THEN 3
            WHEN 'Home & Kitchen' THEN 4
            WHEN 'Beauty & Personal Care' THEN 5
        END
""")
write_csv(
    OUT / "monthly_category_revenue.csv",
    ["month", "category", "revenue", "n_orders"],
    cur.fetchall(),
)

cur.execute("""
    SELECT r.region,
           ROUND(SUM(o.quantity * o.unit_price), 2) AS revenue,
           COUNT(o.order_id) AS n_orders
    FROM orders o
    JOIN resellers r ON r.reseller_id = o.reseller_id
    GROUP BY r.region
    ORDER BY revenue DESC
""")
write_csv(OUT / "region_revenue.csv", ["region", "revenue", "n_orders"], cur.fetchall())

cur.execute("""
    SELECT r.reseller_id,
           r.reseller_name,
           ROUND(SUM(o.quantity * o.unit_price), 2) AS total_spend
    FROM orders o
    JOIN resellers r ON r.reseller_id = o.reseller_id
    GROUP BY r.reseller_id, r.reseller_name
    HAVING total_spend > 50000
    ORDER BY total_spend DESC
    LIMIT 5
""")
write_csv(
    OUT / "top_resellers.csv",
    ["reseller_id", "reseller_name", "total_spend"],
    cur.fetchall(),
)

cur.execute("""
    SELECT r.reseller_id, r.reseller_name, r.region
    FROM resellers r
    LEFT JOIN orders o ON o.reseller_id = r.reseller_id
    WHERE o.order_id IS NULL
""")
write_csv(
    OUT / "zero_order_resellers.csv",
    ["reseller_id", "reseller_name", "region"],
    cur.fetchall(),
)

cur.execute("""
    SELECT r.reseller_id,
           COUNT(*) AS row_count,
           COUNT(o.order_id) AS order_count
    FROM resellers r
    LEFT JOIN orders o ON o.reseller_id = r.reseller_id
    GROUP BY r.reseller_id
    HAVING COUNT(o.order_id) = 0
""")
write_csv(
    OUT / "zero_order_count_demo.csv",
    ["reseller_id", "row_count", "order_count"],
    cur.fetchall(),
)

cur.execute("""
    SELECT ROUND(SUM(quantity * unit_price) / COUNT(*), 2) AS aov
    FROM orders
    WHERE month = 'June' AND status = 'Delivered'
""")
write_csv(OUT / "june_delivered_aov.csv", ["aov"], cur.fetchall())

conn.close()
print(f"Wrote SQL outputs to {OUT}")
