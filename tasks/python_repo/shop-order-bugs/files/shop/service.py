from .models import Order
from .pricing import compute_totals


class OutOfStock(Exception):
    pass


def place_order(inventory, lines, code=None):
    items = []
    for line in lines:
        product = inventory.get(line.sku)
        inventory.reserve(line.sku, line.qty)
        items.append((product, line.qty))
    subtotal, discount, vat, total = compute_totals(items, code)
    return Order(lines, subtotal, discount, vat, total)
