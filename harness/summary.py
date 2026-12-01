"""Summarise results: one row per test (latest log of each), per model.

usage: .venv/bin/python harness/summary.py [logs/<model> | logs] [--tasks]

Columns
  pass     share of runs where the task was fully solved (BFCL: share of correct samples)
  quality  share of individual checks passed (partial credit); BFCL = same as pass
  stable   tasks solved in ALL runs / number of tasks (needs epochs > 1)
  min      wall-clock minutes for the whole test
  s/task   median seconds per run
  out tok  output tokens per run (median) - how verbose / how much thinking
  tok/s    output tokens / model time (includes prompt processing, so lower than pure generation speed)
  toolerr  failed tool calls (bad edits, wrong args...) per run
  limit    runs cut off by the message/time limit (loops, endless thinking)
  errors   runs that crashed (server error, timeout) - counted as fails
--tasks adds a grid per task: one mark per run (+ pass, - fail, ! cut off by limit, E error).
"""
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

ORDER = ["config", "gitbasic", "gitmid", "docs", "git", "agent", "web", "tools", "multiturn", "scripts", "python"]
NAMES = {"scripts": "scripts", "config_ci": "config", "docs": "docs", "web": "web",
         "python_repo": "python", "git_basic": "gitbasic", "git_mid": "gitmid", "git_ops": "git", "agent_skills": "agent"}


def label(log):
    t = log.eval.task.split("/")[-1]
    if t == "bfcl":
        return "multiturn" if "multi_turn" in str(log.eval.task_args.get("categories", "")) else "tools"
    return NAMES.get(t, t)


def is_pass(score):
    v = score.value
    return v in ("C", 1, 1.0, True) or v == "CORRECT"


def summarise(d: Path, show_tasks: bool):
    latest = {}
    for info in list_eval_logs(str(d)):
        log = read_eval_log(info, header_only=True)
        if log.status != "success" or not log.results:
            continue
        k = label(log)
        if k not in latest or log.eval.created > latest[k].eval.created:
            latest[k] = log
    rows, grids = [], []
    for k in ORDER:
        if k not in latest:
            continue
        log = read_eval_log(latest[k].location)
        samples = log.samples or []
        per_task = defaultdict(list)
        quality, secs, outtok, toks, gen_time, terr, lim, errs = [], [], [], 0, 0.0, 0, 0, 0
        for s in samples:
            sc = next(iter(s.scores.values())) if s.scores else None
            ok = bool(sc and is_pass(sc))
            meta = (sc.metadata or {}) if sc else {}
            if meta.get("checks_total"):
                quality.append(meta["checks_passed"] / meta["checks_total"])
            else:
                quality.append(1.0 if ok else 0.0)
            per_task[s.id].append("+" if ok else ("E" if s.error else ("!" if s.limit else "-")))
            errs += s.error is not None
            secs.append(s.total_time or 0)
            o = sum((u.output_tokens or 0) for u in (s.model_usage or {}).values())
            outtok.append(o)
            for e in s.events:
                if e.event == "model" and e.output and e.output.usage:
                    toks += e.output.usage.output_tokens or 0
                    gen_time += e.working_time or 0
            terr += sum(1 for m in s.messages if m.role == "tool" and getattr(m, "error", None))
            lim += s.limit is not None
        n = len(samples)
        passes = sum(m == "+" for v in per_task.values() for m in v)
        epochs = max((len(v) for v in per_task.values()), default=1)
        stable = sum(all(m == "+" for m in v) for v in per_task.values())
        t0, t1 = log.stats.started_at, log.stats.completed_at
        mins = (datetime.fromisoformat(t1) - datetime.fromisoformat(t0)).total_seconds() / 60 if t0 and t1 else 0
        rows.append((k, passes / n if n else 0, st.mean(quality) if quality else 0,
                     f"{stable}/{len(per_task)}" if epochs > 1 else "-", mins,
                     st.median(secs) if secs else 0, int(st.median(outtok)) if outtok else 0,
                     toks / gen_time if gen_time else 0, terr / n if n else 0, lim, errs))
        if show_tasks and k not in ("tools", "multiturn"):
            grids.append((k, per_task))
    return rows, grids


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_tasks = "--tasks" in sys.argv
    root = Path(args[0] if args else "logs")
    if not root.exists():
        print(f"no results in {root}")
        return
    dirs = [root] if any(root.glob("*.eval")) else sorted(p for p in root.iterdir() if p.is_dir())
    for d in dirs:
        rows, grids = summarise(d, show_tasks)
        if not rows:
            continue
        print(f"\n## {d.name}")
        print(f"{'test':10} {'pass':>5} {'quality':>7} {'stable':>6} {'min':>5} {'s/task':>6} {'out tok':>7} {'tok/s':>6} {'toolerr':>7} {'limit':>5} {'errors':>6}")
        for k, p, q, stb, mins, s, o, tps, te, lim, er in rows:
            print(f"{k:10} {p:5.0%} {q:7.0%} {stb:>6} {mins:5.1f} {s:6.0f} {o:7} {tps:6.0f} {te:7.1f} {lim:5} {er:6}")
        tot = sum(r[4] for r in rows)
        print(f"{'total':10} {'':5} {'':7} {'':6} {tot:5.1f}")
        for k, per_task in grids:
            print(f"\n  {k}:")
            for tid, marks in sorted(per_task.items()):
                print(f"    {''.join(marks):5} {tid}")


if __name__ == "__main__":
    main()
