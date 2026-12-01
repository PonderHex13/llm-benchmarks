DISCOUNTS = {"WELCOME10": 10, "VIP25": 25}
VAT_RATE = 0.22


def line_price(product, qty, code=None):
    price = product.price_cents * qty
    if code in DISCOUNTS:
        price = price * (100 - DISCOUNTS[code]) / 100
    return price


def compute_totals(items, code=None):
    """items: list of (product, qty). Returns (subtotal, discount, vat, total) in cents."""
    subtotal = sum(line_price(p, q, code) for p, q in items)
    discount = 0
    if code in DISCOUNTS:
        discount = subtotal * DISCOUNTS[code] / 100
    net = subtotal - discount
    vat = net * VAT_RATE
    return int(subtotal), int(discount), int(vat), int(net + vat)
