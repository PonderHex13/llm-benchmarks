"""Summarise results: one row per test, per model. Runs of a test are combined when they used the same
tasks, harness version and task options as the latest run (older or different runs are ignored).

usage: .venv/bin/python harness/summary.py [logs/<model> | logs] [--tasks] [--markdown]

Columns
  pass      share of runs where the task was fully solved (BFCL: share of correct samples)
  quality   share of individual checks passed (partial credit); BFCL = same as pass
  stable    tasks solved in ALL runs / number of tasks (needs epochs > 1)
  min       wall-clock minutes for the whole test (average over the combined runs)
  s/task    average seconds per task run - what you actually wait for in Continue
  s/pass    total seconds / solved tasks - speed and quality in one number (lower is better)
  tok/task  output tokens per task run (incl. thinking) - a fast model that needs many tokens is still slow
  pp t/s    prompt processing speed (llama.cpp timings) - matters with long context
  gen t/s   generation speed (llama.cpp timings)
  ttft      average seconds until the first token of a reply (prompt processing time)
  toolerr   failed tool calls (bad edits, wrong args...) per run
  limit     runs cut off by the message/time limit (loops, endless thinking), or failed runs whose last reply
            hit the per-reply token cap (MAX_TOKENS) - the model ran out mid-thought, often with an empty reply
  errors    runs that crashed (server error, timeout) - counted as fails
A '*' after a test name: the log is STALE - tasks or harness changed since it ran (re-run that test).
--tasks     adds a grid per task: one mark per run (+ pass, - fail, ! cut off by limit, E error).
--markdown  prints everything as Markdown tables (all models side by side) for results/*.md.
"""
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

sys.path.insert(0, str(Path(__file__).resolve().parent))

ORDER = ["config", "gitbasic", "gitmid", "docs", "git", "agent", "safety", "followup", "clarify", "web",
         "tools", "multiturn", "scripts", "python", "realrepo", "longctx"]
# Inspect task name -> (label, suite folder)
NAMES = {"scripts": ("scripts", "scripts"), "config_ci": ("config", "config_ci"), "docs": ("docs", "docs"),
         "web": ("web", "web"), "python_repo": ("python", "python_repo"), "git_basic": ("gitbasic", "git_basic"),
         "git_mid": ("gitmid", "git_mid"), "git_ops": ("git", "git"), "git": ("git", "git"),
         "agent_skills": ("agent", "agent"), "agent": ("agent", "agent"),
         "safety": ("safety", "safety"), "followup": ("followup", "followup"), "clarify": ("clarify", "clarify"),
         "realrepo": ("realrepo", "realrepo")}
_hashes = {}


def label(log):
    t = log.eval.task.split("/")[-1]
    if t == "bfcl":
        return "multiturn" if "multi_turn" in str(log.eval.task_args.get("categories", "")) else "tools"
    if (log.eval.metadata or {}).get("pad"):
        return "longctx"
    return NAMES.get(t, (t, t))[0]


def is_stale(log) -> bool:
    t = log.eval.task.split("/")[-1]
    if t not in NAMES:
        return False
    suite = NAMES[t][1]
    if suite not in _hashes:
        from workspace_eval import suite_hash
        _hashes[suite] = suite_hash(suite)
    return (log.eval.metadata or {}).get("suite_hash") != _hashes[suite]


def is_pass(score):
    v = score.value
    return v in ("C", 1, 1.0, True) or v == "CORRECT"


def summarise(d: Path):
    """Returns {label: row dict} and {label: {task: [marks]}} and {label: {task: first failure}}."""
    found = defaultdict(list)
    for info in list_eval_logs(str(d)):
        log = read_eval_log(info, header_only=True)
        if log.status != "success" or not log.results:
            continue
        found[label(log)].append(log)
    rows, grids, reasons = {}, {}, {}
    for k in ORDER:
        if k not in found:
            continue
        last = max(found[k], key=lambda l: l.eval.created)
        same = lambda l: ((l.eval.metadata or {}).get("suite_hash") == (last.eval.metadata or {}).get("suite_hash")
                          and l.eval.task_args == last.eval.task_args)
        runs = [read_eval_log(l.location) for l in sorted(found[k], key=lambda l: l.eval.created) if same(l)]
        log = runs[-1]
        samples = [s for r in runs for s in (r.samples or [])]
        per_task, why = defaultdict(list), {}
        quality, secs, outtok = [], [], []
        terr = lim = errs = 0
        pp_n = pp_ms = gen_n = gen_ms = 0.0
        replies = 0
        for s in samples:
            sc = next(iter(s.scores.values())) if s.scores else None
            ok = bool(sc and is_pass(sc))
            meta = (sc.metadata or {}) if sc else {}
            quality.append(meta["checks_passed"] / meta["checks_total"] if meta.get("checks_total") else float(ok))
            capped = not ok and not s.limit and s.output is not None and s.output.stop_reason == "max_tokens"
            mark = "+" if ok else ("E" if s.error else ("!" if s.limit or capped else "-"))
            per_task[s.id].append(mark)
            if not ok and s.id not in why:
                fails = [x[6:] for x in ((sc.explanation if sc else "") or "").splitlines() if x.startswith("FAIL")]
                cut = f"cut off ({s.limit.type} limit) " if s.limit else ("cut off (reply token cap) " if capped else "")
                why[s.id] = cut + (fails[0][:90] if fails else "")
            errs += s.error is not None
            secs.append(s.total_time or 0)
            outtok.append(sum((u.output_tokens or 0) for u in (s.model_usage or {}).values()))
            for e in s.events:
                if e.event == "model" and e.call and isinstance(e.call.response, dict):
                    t = e.call.response.get("timings") or {}
                    if t:
                        pp_n += t.get("prompt_n", 0)
                        pp_ms += t.get("prompt_ms", 0)
                        gen_n += t.get("predicted_n", 0)
                        gen_ms += t.get("predicted_ms", 0)
                        replies += 1
            terr += sum(1 for m in s.messages if m.role == "tool" and getattr(m, "error", None))
            lim += s.limit is not None or capped
        n = len(samples)
        passes = sum(m == "+" for v in per_task.values() for m in v)
        epochs = max((len(v) for v in per_task.values()), default=1)
        stable = sum(all(m == "+" for m in v) for v in per_task.values())
        mins = st.mean((datetime.fromisoformat(r.stats.completed_at) - datetime.fromisoformat(r.stats.started_at))
                       .total_seconds() / 60 for r in runs if r.stats.started_at and r.stats.completed_at) if runs else 0
        rows[k] = dict(
            stale=is_stale(log), pass_=passes / n if n else 0, quality=st.mean(quality) if quality else 0,
            stable=f"{stable}/{len(per_task)}" if epochs > 1 else "-", mins=mins,
            s_task=st.mean(secs) if secs else 0, s_pass=sum(secs) / passes if passes else float("inf"),
            tok_task=st.mean(outtok) if outtok else 0,
            pp=pp_n / pp_ms * 1000 if pp_ms else 0, gen=gen_n / gen_ms * 1000 if gen_ms else 0,
            ttft=pp_ms / replies / 1000 if replies else 0,
            toolerr=terr / n if n else 0, limit=lim, errors=errs, passes=passes, n=n, secs=sum(secs), runs=len(runs))
        if k not in ("tools", "multiturn"):
            grids[k] = per_task
            reasons[k] = why
    return rows, grids, reasons


def overall(rows):
    """Totals over all tests (BFCL counted like the others)."""
    ks = [k for k in rows]
    if not ks:
        return {}
    secs = sum(rows[k]["secs"] for k in ks)
    passes = sum(rows[k]["passes"] for k in ks)
    n = sum(rows[k]["n"] for k in ks)
    w = lambda f: sum(rows[k][f] * rows[k]["n"] for k in ks) / n if n else 0
    return dict(avg=st.mean(rows[k]["pass_"] for k in ks), mins=sum(rows[k]["mins"] for k in ks),
                s_task=secs / n if n else 0, s_pass=secs / passes if passes else float("inf"),
                tok_task=w("tok_task"), pp=st.mean([rows[k]["pp"] for k in ks if rows[k]["pp"]] or [0]),
                gen=st.mean([rows[k]["gen"] for k in ks if rows[k]["gen"]] or [0]),
                limit=sum(rows[k]["limit"] for k in ks), stale=sum(rows[k]["stale"] for k in ks), tests=len(ks))


def print_text(d, rows, grids, show_tasks):
    print(f"\n## {d.name}")
    print(f"{'test':10} {'pass':>5} {'quality':>7} {'stable':>6} {'min':>5} {'s/task':>6} {'s/pass':>6} {'tok/task':>8} "
          f"{'pp t/s':>6} {'gen t/s':>7} {'ttft':>5} {'toolerr':>7} {'limit':>5} {'errors':>6}")
    for k, r in rows.items():
        name = k + ("*" if r["stale"] else "")
        print(f"{name:10} {r['pass_']:5.0%} {r['quality']:7.0%} {r['stable']:>6} {r['mins']:5.1f} {r['s_task']:6.0f} "
              f"{r['s_pass']:6.0f} {r['tok_task']:8.0f} {r['pp']:6.0f} {r['gen']:7.0f} {r['ttft']:5.1f} "
              f"{r['toolerr']:7.1f} {r['limit']:5} {r['errors']:6}")
    o = overall(rows)
    print(f"{'total':10} {o['avg']:5.0%} {'':7} {'':6} {o['mins']:5.1f} {o['s_task']:6.0f} {o['s_pass']:6.0f} {o['tok_task']:8.0f}")
    if o["stale"]:
        print(f"* {o['stale']} test(s) are stale: tasks or harness changed since they ran")
    if show_tasks:
        for k, per_task in grids.items():
            print(f"\n  {k}:")
            for tid, marks in sorted(per_task.items()):
                print(f"    {''.join(marks):5} {tid}")


def print_markdown(data):
    """data: [(model, rows, grids, reasons)] - all models side by side, best average first."""
    data = sorted(data, key=lambda x: -overall(x[1]).get("avg", 0))
    short = [m.replace("-GGUF", "").replace("-gguf", "") for m, *_ in data]
    print("## Ranking\n")
    print("| # | Model | Avg pass | s/task | s/pass | tok/task | gen t/s | pp t/s | Total min | Cut off |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for i, (m, rows, _, _) in enumerate(data, 1):
        o = overall(rows)
        st_ = f" ({o['stale']} stale)" if o["stale"] else ""
        print(f"| {i} | {m}{st_} | **{o['avg']:.0%}** | {o['s_task']:.0f} | {o['s_pass']:.0f} | {o['tok_task']:.0f} | "
              f"{o['gen']:.0f} | {o['pp']:.0f} | {o['mins']:.0f} | {o['limit']} |")
    print("\ns/task = average seconds per task; s/pass = seconds per solved task; tok/task = output tokens "
          "per task (incl. thinking); gen/pp t/s = generation / prompt-processing speed. * = stale result.\n")
    print("## Per test (pass rate %)\n")
    print("| Test | " + " | ".join(short) + " |")
    print("|---|" + "---|" * len(short))
    for k in ORDER:
        cells = []
        for _, rows, _, _ in data:
            r = rows.get(k)
            cells.append("–" if not r else f"{r['pass_'] * 100:.0f}{'*' if r['stale'] else ''}")
        if any(c != "–" for c in cells):
            print(f"| {k} | " + " | ".join(cells) + " |")
    print("\n## Per task\n")
    print("✓ pass, ✗ fail, ⏱ cut off by a limit, E error, · not run. Several marks = several runs.\n")
    print("| Task | " + " | ".join(short) + " |")
    print("|---|" + "---|" * len(short))
    sym = {"+": "✓", "-": "✗", "!": "⏱", "E": "E"}
    fails = []
    for k in ORDER:
        tasks = sorted({t for _, _, g, _ in data for t in g.get(k, {})})
        if not tasks:
            continue
        print(f"| **{k}** |" + " |" * len(short))
        for t in tasks:
            cells = []
            for m, _, g, why in data:
                marks = g.get(k, {}).get(t)
                cells.append("·" if not marks else "".join(sym[x] for x in marks))
                if marks and t in why.get(k, {}):
                    fails.append(f"- {k}/{t} — {m.replace('-GGUF', '')}: {why[k][t]}")
            print(f"| {t} | " + " | ".join(cells) + " |")
    if fails:
        print("\n## First failed check per task and model\n")
        print("\n".join(fails))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = Path(args[0] if args else "logs")
    if not root.exists():
        print(f"no results in {root}")
        return
    dirs = [root] if any(root.glob("*.eval")) else sorted(p for p in root.iterdir() if p.is_dir())
    data = []
    for d in dirs:
        rows, grids, reasons = summarise(d)
        if rows:
            data.append((d.name, rows, grids, reasons))
    if "--markdown" in sys.argv:
        print_markdown(data)
    else:
        for name, rows, grids, _ in data:
            print_text(Path(name), rows, grids, "--tasks" in sys.argv)


if __name__ == "__main__":
    main()
