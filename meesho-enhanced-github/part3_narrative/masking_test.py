from masking import alias_for, assert_no_raw_names_leak


def test_alias():
    assert alias_for("RS019") == "ALIAS-19"
    assert alias_for("RS006") == "ALIAS-06"


def test_top_reseller_names_are_masked():
    names = [
        "Mumbai Reseller 1",
        "Mumbai Reseller 4",
        "Hyderabad Reseller 6",
        "Lucknow Reseller 6",
        "Jaipur Reseller 5",
    ]

    safe_text = (
        "West region ALIAS-19 and ALIAS-22, South region ALIAS-12, "
        "North region ALIAS-06, and North region ALIAS-05 are referenced by alias."
    )
    unsafe_text = "Mumbai Reseller 1 had the highest spend."

    assert assert_no_raw_names_leak(safe_text, names) is True
    assert assert_no_raw_names_leak(unsafe_text, names) is False
