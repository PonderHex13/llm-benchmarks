"""Early-stop gate: print the combined pass rate of the given tests (latest log each) and
exit 1 if it is below the threshold.  usage: gate.py logs/<model> <threshold> test [test ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from summary import summarise  # noqa: E402

d, thr, tests = Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3:]
rows, _ = summarise(d, False)
got = {r[0]: r[1] for r in rows if r[0] in tests}
rate = sum(got.values()) / len(got) if got else 0.0
print(f"gate: {', '.join(f'{k} {v:.0%}' for k, v in got.items())} -> {rate:.0%} (need {thr:.0%})")
sys.exit(0 if rate >= thr else 1)
