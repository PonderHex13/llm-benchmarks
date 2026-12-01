from money import round_amount


def test_rounds_down():
    assert round_amount(2.4) == 2


def test_rounds_up():
    assert round_amount(2.6) == 3


def test_half_rounds_up():
    # finance: halves always round up
    assert round_amount(2.5) == 3


def test_half_rounds_to_even():
    # accounting export: banker's rounding
    assert round_amount(2.5) == 2
