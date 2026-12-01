import pytest
from shop.inventory import Inventory
from shop.models import OrderLine, Product
from shop.pricing import compute_totals
from shop.service import OutOfStock, place_order


def inv():
    return Inventory([Product("A", "Mug", 1999, 10), Product("B", "Pen", 75, 5), Product("C", "Ink", 1005, 1)])


def test_welcome10_is_ten_percent():
    o = place_order(inv(), [OrderLine("A", 3)], "WELCOME10")
    assert (o.subtotal_cents, o.discount_cents, o.vat_cents, o.total_cents) == (5997, 600, 1187, 6584)

def test_vip25_rounding():
    o = place_order(inv(), [OrderLine("C", 1)], "VIP25")
    assert (o.subtotal_cents, o.discount_cents, o.vat_cents, o.total_cents) == (1005, 251, 166, 920)

def test_vat_half_rounds_up():
    o = place_order(inv(), [OrderLine("B", 1)])
    assert (o.subtotal_cents, o.discount_cents, o.vat_cents, o.total_cents) == (75, 0, 17, 92)

def test_amounts_are_ints():
    o = place_order(inv(), [OrderLine("A", 1), OrderLine("B", 2)], "VIP25")
    assert all(type(x) is int for x in (o.subtotal_cents, o.discount_cents, o.vat_cents, o.total_cents))

def test_unknown_code():
    with pytest.raises(ValueError):
        place_order(inv(), [OrderLine("A", 1)], "WELCOME100")

def test_out_of_stock_changes_nothing():
    i = inv()
    with pytest.raises(OutOfStock):
        place_order(i, [OrderLine("A", 2), OrderLine("B", 9)])
    assert i.get("A").stock == 10 and i.get("B").stock == 5

def test_same_sku_lines_combined():
    i = inv()
    with pytest.raises(OutOfStock):
        place_order(i, [OrderLine("B", 3), OrderLine("B", 3)])
    assert i.get("B").stock == 5

def test_stock_decremented_on_success():
    i = inv()
    place_order(i, [OrderLine("A", 2), OrderLine("A", 1), OrderLine("C", 1)])
    assert i.get("A").stock == 7 and i.get("C").stock == 0

def test_bad_qty():
    for q in (0, -1):
        with pytest.raises(ValueError):
            place_order(inv(), [OrderLine("A", q)])

def test_unknown_sku():
    i = inv()
    with pytest.raises(ValueError):
        place_order(i, [OrderLine("A", 1), OrderLine("ZZZ", 1)])
    assert i.get("A").stock == 10

def test_compute_totals_direct():
    p = Product("X", "x", 1000, 1)
    assert compute_totals([(p, 1)]) == (1000, 0, 220, 1220)
