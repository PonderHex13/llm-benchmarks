cat > config.py <<'PY'
PORT = 8080
GREETING = "Hello"
PY
cat > app.py <<'PY'
from config import PORT, GREETING


def main():
    print(f"{GREETING}, serving on port {PORT + 0}")


if __name__ == "__main__":
    main()
PY
printf '__pycache__/\n' > .gitignore
git init -q -b main && git add -A && git commit -qm "Initial app"
# uncommitted work: config.py is broken, app.py has a new (good) function, report.py is new
cat > config.py <<'PY'
PORT = "eighty-eighty"
GREETING = "Hello"
PY
cat > app.py <<'PY'
from config import PORT, GREETING


def monthly_report(rows):
    """Sum the amount column per month. (work in progress, not wired up yet)"""
    totals = {}
    for month, amount in rows:
        totals[month] = totals.get(month, 0) + amount
    return totals


def main():
    print(f"{GREETING}, serving on port {PORT + 0}")


if __name__ == "__main__":
    main()
PY
cat > report.py <<'PY'
from app import monthly_report

print(monthly_report([("2026-10", 5), ("2026-10", 7), ("2026-11", 1)]))
PY
