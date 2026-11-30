import csv


def mom_growth(previous: float, current: float) -> float:
    if previous == 0:
        raise ValueError("previous revenue cannot be zero")
    return round((current - previous) / previous * 100, 2)


def is_flagged(mom_pct: float, threshold: float = 8.0) -> str:
    change = abs(mom_pct)

    if change > threshold:
        return "flagged"
    if change < threshold:
        return "not_flagged"
    return "escalate_exact_boundary"


def validate_feed(csv_path: str) -> tuple[bool, list[str]]:
    errors = []

    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)

        for line_number, row in enumerate(reader, start=2):
            month = row.get("month", "")
            category = row.get("category", "")
            revenue = row.get("revenue", "")

            if not category.strip():
                errors.append(
                    f"line {line_number}: missing category (month={month})"
                )

            if not revenue.strip():
                errors.append(
                    f"line {line_number}: missing revenue (category={category})"
                )
                continue

            try:
                revenue_value = float(revenue)
            except ValueError:
                errors.append(
                    f"line {line_number}: revenue not numeric: {revenue!r}"
                )
                continue

            if revenue_value < 0:
                errors.append(
                    f"line {line_number}: negative revenue ({revenue_value}) "
                    f"for category={category}"
                )

    return (len(errors) == 0, errors)
