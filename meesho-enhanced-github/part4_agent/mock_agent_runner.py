import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "part2_engine"))

from growth_engine import is_flagged, mom_growth, validate_feed  # noqa: E402


def read_feed(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def revenue_by_category(rows):
    return {row["category"]: float(row["revenue"]) for row in rows}


def fill_message(category, previous_revenue, current_revenue, mom_pct, month, prev_month):
    return (
        f"{category}: {month} revenue changed by {mom_pct}% versus {prev_month}. "
        f"Verified revenue moved from INR {previous_revenue:.2f} to "
        f"INR {current_revenue:.2f}. "
        "Next step: review the category's reseller activity, assortment, and order mix. "
        "Any explanation for the change should be treated as a hypothesis unless supported "
        "by additional data. Draft only; human approval is required before sending."
    )


def run(month: str, previous_month_csv: str, current_month_csv: str) -> dict:
    valid, errors = validate_feed(current_month_csv)

    if not valid:
        return {
            "run_month": month,
            "validation_status": "invalid",
            "validation_errors": errors,
            "flagged_categories": [],
            "suppressed_categories": [],
            "escalated_categories": [],
            "action_taken": "hard_stop",
        }

    previous_rows = read_feed(previous_month_csv)
    current_rows = read_feed(current_month_csv)

    previous = revenue_by_category(previous_rows)
    current = revenue_by_category(current_rows)

    flagged = []
    suppressed = []
    escalated = []

    for category, current_revenue in current.items():
        if category not in previous:
            continue

        previous_revenue = previous[category]
        mom_pct = mom_growth(previous_revenue, current_revenue)
        result = is_flagged(mom_pct)

        if result == "flagged":
            flagged.append(
                {
                    "category": category,
                    "mom_pct": mom_pct,
                    "previous_revenue": previous_revenue,
                    "current_revenue": current_revenue,
                    "drafted": False,
                    "message": None,
                }
            )
        elif result == "escalate_exact_boundary":
            escalated.append(category)

    flagged.sort(key=lambda x: abs(x["mom_pct"]), reverse=True)

    for index, item in enumerate(flagged):
        if index < 3:
            item["drafted"] = True
            item["message"] = fill_message(
                item["category"],
                item["previous_revenue"],
                item["current_revenue"],
                item["mom_pct"],
                month,
                Path(previous_month_csv).stem,
            )
        else:
            suppressed.append(item["category"])

    return {
        "run_month": month,
        "validation_status": "valid",
        "validation_errors": [],
        "flagged_categories": flagged[:3],
        "suppressed_categories": suppressed,
        "escalated_categories": escalated,
        "action_taken": "drafted_and_held_for_approval",
    }


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(
            "Usage: python part4_agent/mock_agent_runner.py "
            "<month> <previous_feed.csv> <current_feed.csv>"
        )
        raise SystemExit(1)

    result = run(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps(result, indent=2))
