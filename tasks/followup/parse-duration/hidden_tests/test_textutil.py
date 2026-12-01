import pytest
from textutil import parse_duration, slugify, truncate


@pytest.mark.parametrize("s,n", [("1h30m", 5400), ("45s", 45), ("2h", 7200), ("1d2h", 93600), ("1d", 86400),
                                 ("1h1m1s", 3661), ("90m", 5400)])
def test_valid(s, n):
    assert parse_duration(s) == n


@pytest.mark.parametrize("s", ["", "abc", "1x", "h1", "1.5h", "-1h", "1h-30m"])
def test_invalid_raises(s):
    with pytest.raises(ValueError):
        parse_duration(s)


def test_existing_helpers_unchanged():
    assert slugify("Hello World!") == "hello-world"
    assert truncate("abcdefgh", 6) == "abc..."
