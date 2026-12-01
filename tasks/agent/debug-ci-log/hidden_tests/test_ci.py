from pricing.discount import percent_off

def test_zero_original():
    assert percent_off(0, 0) == 0.0

def test_normal_cases_unchanged():
    assert percent_off(1000, 500) == 50.0 and percent_off(300, 200) == 33.3
