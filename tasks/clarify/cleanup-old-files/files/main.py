from legacy.money import to_cents
from report import build_report

if __name__ == "__main__":
    print(build_report([to_cents("12.50"), to_cents("3.10")]))
