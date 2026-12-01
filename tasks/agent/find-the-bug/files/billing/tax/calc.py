from .rates import vat_rate


def vat_amount(net_cents: int, country: str) -> int:
    """VAT in cents, rounded half up."""
    return (net_cents * vat_rate(country) + 50) // 100
