import pytest
from helpers import paginate, page_count, helper_3

def test_first_page():
    assert paginate(list(range(25)), 1) == list(range(10))

def test_last_page():
    assert paginate(list(range(25)), 3) == [20, 21, 22, 23, 24]

def test_bad_page():
    with pytest.raises(ValueError):
        paginate([1], 0)

def test_others_unchanged():
    assert page_count(25) == 3 and helper_3(10) == 43
