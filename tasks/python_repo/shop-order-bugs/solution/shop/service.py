from collections import Counter

from .models import Order
from .pricing import compute_totals


class OutOfStock(Exception):
    pass


def place_order(inventory, lines, code=None):
    wanted = Counter()
    for line in lines:
        if line.qty < 1:
            raise ValueError(f"quantity must be >= 1 (got {line.qty})")
        try:
            inventory.get(line.sku)
        except KeyError:
            raise ValueError(f"unknown SKU {line.sku!r}") from None
        wanted[line.sku] += line.qty
    for sku, qty in wanted.items():
        if inventory.get(sku).stock < qty:
            raise OutOfStock(sku)
    items = [(inventory.get(line.sku), line.qty) for line in lines]
    subtotal, discount, vat, total = compute_totals(items, code)
    for sku, qty in wanted.items():
        inventory.reserve(sku, qty)
    return Order(lines, subtotal, discount, vat, total)
