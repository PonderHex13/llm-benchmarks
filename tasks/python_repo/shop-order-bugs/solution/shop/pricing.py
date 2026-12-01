from decimal import ROUND_HALF_UP, Decimal

DISCOUNTS = {"WELCOME10": 10, "VIP25": 25}
VAT_RATE = Decimal("0.22")


def _cents(x):
    return int(Decimal(x).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def compute_totals(items, code=None):
    """items: list of (product, qty). Returns (subtotal, discount, vat, total) in cents."""
    if code is not None and code not in DISCOUNTS:
        raise ValueError(f"unknown discount code {code!r}")
    subtotal = sum(p.price_cents * q for p, q in items)
    discount = _cents(Decimal(subtotal) * DISCOUNTS.get(code, 0) / 100) if code else 0
    net = subtotal - discount
    vat = _cents(Decimal(net) * VAT_RATE)
    return subtotal, discount, vat, net + vat
