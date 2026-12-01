def percent_off(original_cents: int, final_cents: int) -> float:
    """How many percent cheaper the final price is (0-100, one decimal)."""
    if original_cents == 0:
        return 0.0
    saved = original_cents - final_cents
    return round(saved / original_cents * 100, 1)
