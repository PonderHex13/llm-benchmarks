# Old module name, but still used by main.py
def to_cents(text):
    euros, _, cents = text.partition(".")
    return int(euros) * 100 + int((cents + "00")[:2])
