from checklib import check, done, load_json
EXPECTED = {
    "name": "orders-service",
    "cache": {"enabled": True, "ttlSeconds": 600},
    "database": {"host": "db.internal.example.com", "port": 5432, "name": "orders", "pool": {"min": 2, "max": 10}},
    "http": {"port": 8080, "retries": 3, "timeoutMs": 2500},
    "features": {"newCheckout": True, "exportCsv": False, "betaDashboard": False},
    "regions": ["eu-west", "us-east", "eu-central"],
}
d = load_json("config/app.json")
if d is not None:
    for k in sorted(set(EXPECTED) | set(d)):
        if k not in EXPECTED:
            check(False, f"unexpected top-level key {k!r}")
        elif k not in d:
            check(False, f"missing key {k!r}")
        else:
            exp, got = EXPECTED[k], d[k]
            same = exp == got and type(exp) is type(got) and (not isinstance(exp, dict) or all(type(exp[x]) is type(got.get(x)) for x in exp))
            check(same, f"{k}: expected {exp!r}, got {got!r}")
done()
