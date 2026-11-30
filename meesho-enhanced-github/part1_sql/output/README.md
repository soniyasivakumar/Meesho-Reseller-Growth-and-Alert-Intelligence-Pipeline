# Part 1 SQL output

Run:

```bash
python part1_sql/run_queries.py
```

This creates the CSV outputs in this directory.

The zero-order reseller check intentionally has both:

- `COUNT(*) = 1`
- `COUNT(order_id) = 0`

for RS024. A `LEFT JOIN` keeps the unmatched reseller as one row whose order columns are NULL. `COUNT(*)` counts that row, while `COUNT(order_id)` ignores the NULL. Therefore `COUNT(order_id)` is the correct way to identify the zero-match case.
