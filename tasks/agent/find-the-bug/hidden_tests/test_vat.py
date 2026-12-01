from billing.pdf import render_invoice
from billing.tax.rates import VAT_RATES
from billing.legacy_vat import LEGACY_VAT

def test_at_is_20():
    assert VAT_RATES["AT"] == 20
    assert render_invoice(10000, "AT") == "Net 100.00  VAT 20.00  Total 120.00"

def test_other_countries_unchanged():
    assert VAT_RATES == {"SI": 22, "DE": 19, "AT": 20, "IT": 22, "HR": 25, "FR": 20}

def test_legacy_untouched():
    assert LEGACY_VAT == {"SI": 22, "DE": 16, "AT": 20}
