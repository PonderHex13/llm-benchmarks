from .tax.calc import vat_amount


def invoice_totals(net_cents: int, country: str) -> dict:
    vat = vat_amount(net_cents, country)
    return {"net": net_cents, "vat": vat, "gross": net_cents + vat}
