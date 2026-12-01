from .invoice import invoice_totals


def render_invoice(net_cents: int, country: str) -> str:
    t = invoice_totals(net_cents, country)
    return f"Net {t['net']/100:.2f}  VAT {t['vat']/100:.2f}  Total {t['gross']/100:.2f}"
