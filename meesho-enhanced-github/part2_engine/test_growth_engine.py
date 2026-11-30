from pathlib import Path

from growth_engine import is_flagged, mom_growth, validate_feed


ROOT = Path(__file__).resolve().parents[1]


def test_april_may_ethnic_wear():
    growth = mom_growth(104520.77, 185107.61)
    assert growth == 77.1
    assert is_flagged(growth) == "flagged"


def test_may_june_beauty():
    growth = mom_growth(35542.11, 37559.07)
    assert growth == 5.67
    assert is_flagged(growth) == "not_flagged"


def test_exact_boundary():
    growth = mom_growth(100000, 108000)
    assert growth == 8.0
    assert is_flagged(growth) == "escalate_exact_boundary"


def test_corrupted_feed():
    fixture = ROOT / "part2_engine" / "fixtures" / "corrupted_feed.csv"
    valid, errors = validate_feed(str(fixture))

    assert valid is False
    assert errors == [
        "line 3: negative revenue (-4200.0) for category=Western Wear",
        "line 4: missing category (month=July)",
        "line 6: missing revenue (category=Home & Kitchen)",
    ]


def test_valid_feed():
    fixture = ROOT / "part1_sql" / "output" / "monthly_category_revenue.csv"
    valid, errors = validate_feed(str(fixture))

    assert valid is True
    assert errors == []
