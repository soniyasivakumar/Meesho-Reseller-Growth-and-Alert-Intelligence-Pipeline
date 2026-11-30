# Meesho Reseller Growth & Alert Intelligence Pipeline

A small offline pipeline for monthly reseller-operations monitoring.

The idea is deliberately simple: first calculate the business numbers in SQL, then use a small Python guardrail to decide what counts as a significant change, then turn only those verified values into a short stakeholder draft. The final mock agent holds the drafts for human approval instead of sending anything.

## Project structure

```text
data/
  generate_dataset.py
  resellers.csv
  orders.csv
  meesho_reseller.db

part1_sql/
  queries.sql
  run_queries.py
  output/

part2_engine/
  growth_engine.py
  test_growth_engine.py
  fixtures/

part3_narrative/
  prompt_pack.md
  narrative_report.md
  masking.py
  masking_test.py

part4_agent/
  agent_spec.md
  mock_agent_runner.py
```

## Requirements

Python 3.10+ is enough. The main pipeline uses only the Python standard library.

`pytest` is only needed if you want to run the test suite.

No API key, paid service, hosted account, or real LLM is required.

## 1. Regenerate the dataset

The dataset generator is seeded with `random.Random(42)`. Do not change the seed, weights, or row counts because the assignment's acceptance values are based on this exact generator.

From the repository root:

```bash
python data/generate_dataset.py
```

This creates:

- `data/resellers.csv` — 24 resellers
- `data/orders.csv` — 900 orders
- `data/meesho_reseller.db` — SQLite database

## 2. Run Part 1

```bash
python part1_sql/run_queries.py
```

The script reads the SQLite database and writes:

- `part1_sql/output/monthly_category_revenue.csv`
- `part1_sql/output/region_revenue.csv`
- `part1_sql/output/top_resellers.csv`
- `part1_sql/output/zero_order_resellers.csv`
- `part1_sql/output/zero_order_count_demo.csv`
- `part1_sql/output/june_delivered_aov.csv`

The most important output is `monthly_category_revenue.csv`. It is the direct feed into Part 2 and Part 4.

## 3. Run Part 2 tests

Install pytest if needed:

```bash
python -m pip install pytest
```

Then:

```bash
pytest part2_engine/test_growth_engine.py
```

The growth rule is:

- absolute MoM change > 8% → `flagged`
- absolute MoM change < 8% → `not_flagged`
- absolute MoM change exactly 8% → `escalate_exact_boundary`

The exact-boundary case is intentionally held for human review rather than being silently classified.

## 4. Part 3

`part3_narrative/prompt_pack.md` contains the reusable prompt structure.

The actual implementation used by the mock runner is an offline template-fill function in `part4_agent/mock_agent_runner.py`. It uses the same basic rules: supplied values only, clear fact/hypothesis distinction, and no raw reseller names.

The worked examples and chart-choice discussion are in:

```text
part3_narrative/narrative_report.md
```

The masking helper is:

```text
part3_narrative/masking.py
```

Run its small tests with:

```bash
pytest part3_narrative/masking_test.py
```

## 5. Run Part 4

The mock agent takes:

```text
month
previous_month_csv
current_month_csv
```

The runner needs the relevant two monthly feeds. The repository keeps the single Part 1 output as the source of truth, so a convenient way to create those two feeds is:

```bash
python - <<'PY'
import csv
from pathlib import Path

src = Path("part1_sql/output/monthly_category_revenue.csv")
out = Path("part4_agent/tmp_feeds")
out.mkdir(exist_ok=True)

with src.open() as f:
    rows = list(csv.DictReader(f))

for month in ["April", "May", "June"]:
    with (out / f"{month}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["month", "category", "revenue", "n_orders"])
        writer.writeheader()
        writer.writerows(r for r in rows if r["month"] == month)
PY
```

Then:

```bash
python part4_agent/mock_agent_runner.py \
  May \
  part4_agent/tmp_feeds/April.csv \
  part4_agent/tmp_feeds/May.csv
```

and:

```bash
python part4_agent/mock_agent_runner.py \
  June \
  part4_agent/tmp_feeds/May.csv \
  part4_agent/tmp_feeds/June.csv
```

For the corrupted-feed Hard Stop:

```bash
python part4_agent/mock_agent_runner.py \
  July \
  part4_agent/tmp_feeds/June.csv \
  part2_engine/fixtures/corrupted_feed.csv
```

The runner returns one JSON object for every run. It never sends an email or calls an external service.

## How the Parts connect

```text
Part 1
SQL calculates verified revenue
        |
        v
Part 2
validates the feed + calculates MoM + applies 8% rule
        |
        v
Part 3
defines the narrative rules and worked stakeholder examples
        |
        v
Part 4
loads the verified feed, flags/sorts/caps drafts,
and holds them for human approval
```

This mirrors a simple intake → calculate → draft → validate → human-review workflow.

## Acceptance checks

The seeded data should produce:

- May vs April: all five categories flagged.
- June vs May: four categories flagged; Beauty & Personal Care at 5.67% is not flagged.
- Exact 8.0% change: `escalate_exact_boundary`.
- Corrupted feed: exactly three validation errors and a Hard Stop.
- Part 4 drafts at most three flagged categories, ordered by absolute MoM change.
- Numbers in drafted messages come from the verified Part 1/Part 2 values.

## Reference

The implementation follows the supplied IITRPF-AAITN project brief. The only external documentation needed for implementation is normal Python standard-library documentation; the core business rules and acceptance values come from the brief itself.

## Interactive dashboard

[Open dashboard](index.html) (enable GitHub Pages from the main branch, root folder).

Power BI import assets are in `powerbi/`. The browser dashboard is HTML; a native PBIX report is not included. This independent project uses synthetic data and is not affiliated with Meesho.


## Reproducibility and validation

AI-assisted extension: 8/8 automated checks passed on the supplied dataset. See `validation_report.json` for actual results.

```bash
python validate.py
```

The validation script uses Python standard library only. Review the checks and reproduce them before claiming independent implementation.
