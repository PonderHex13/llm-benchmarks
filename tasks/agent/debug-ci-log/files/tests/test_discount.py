from pricing.discount import percent_off


def test_half_price():
    assert percent_off(1000, 500) == 50.0


def test_free_item():
    # free sample products have original price 0 -> no discount
    assert percent_off(0, 0) == 0.0
