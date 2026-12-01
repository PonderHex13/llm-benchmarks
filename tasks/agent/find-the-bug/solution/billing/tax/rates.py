"""VAT rates per country (percent). Source: EU Commission, 2026."""
VAT_RATES = {
    "SI": 22,
    "DE": 19,
    "AT": 20,
    "IT": 22,
    "HR": 25,
    "FR": 20,
}


def vat_rate(country: str) -> int:
    return VAT_RATES[country]
