"""Autocomplete (fill-in-the-middle) test: how well and how fast a model completes code at the cursor,
the way Continue's tab autocomplete asks it.

usage:
  .venv/bin/python harness/fim_eval.py --make-cases          # (re)build fim/cases.jsonl from the task files
  .venv/bin/python harness/fim_eval.py <model>[:mode] ...    # test models (each loaded alone)
modes:
  fim    (default) Continue's Qwen FIM prompt: <|fim_prefix|>{prefix}<|fim_suffix|>{suffix}<|fim_middle|>
  plain  only the text before the cursor (for models whose FIM tokens may be untrained)

How it works: each case is a real file from tasks/ with one line (or a 3-line block) removed. The model gets the
text before and after the gap, like Continue sends it (max ~2048 prompt tokens, as in the user's config), and must
produce the missing text. Raw /completions request, temperature 0, max 128 tokens, Continue's stop tokens.
Scores:  exact   = the completion (cut to the same number of lines) equals the removed text
         similar = character similarity to the removed text (partial credit, 0-100%)
         ms      = median / 90th percentile response time - autocomplete must feel instant (< ~500 ms)
Results: printed + saved to logs/fim/<date>.json
"""
from __future__ import annotations

import difflib
import json
import random
import statistics as st
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "fim" / "cases.jsonl"
BASE = "http://127.0.0.1:13305/api/v1"
LANGS = {".py": "python", ".sh": "bash", ".ps1": "powershell", ".psm1": "powershell", ".yml": "yaml",
         ".yaml": "yaml", ".js": "javascript", ".mjs": "javascript", ".css": "css", ".html": "html",
         ".json": "json", ".md": "markdown", "Dockerfile": "docker", ".tf": "terraform"}
STOP = ["<|endoftext|>", "<|fim_prefix|>", "<|fim_middle|>", "<|fim_suffix|>", "<|fim_pad|>", "<|repo_name|>",
        "<|file_sep|>", "<|im_start|>", "<|im_end|>"]
PREFIX_CHARS, SUFFIX_CHARS = 5000, 2000  # ~2048 tokens in total, like maxPromptTokens: 2048


# ---------------------------------------------------------------- cases

def make_cases(per_lang: int = 4, seed: int = 42) -> None:
    rng = random.Random(seed)
    files = {}
    for p in sorted(list((ROOT / "tasks").rglob("*")) + list((ROOT / "tasks_archive").rglob("*"))):
        if not p.is_file() or "hidden_tests" in p.parts:
            continue
        lang = LANGS.get(p.name) or LANGS.get(p.suffix)
        if not lang:
            continue
        lines = p.read_text(errors="replace").splitlines(keepends=True)
        if 10 <= len(lines) <= 400:
            files.setdefault(lang, []).append((p, lines))
    comment = ("#", "//", "<!--", "/*", "*", "--")
    good = lambda l, lang: 12 <= len(l.strip()) <= 120 and (lang == "markdown" or not l.strip().startswith(comment))
    out = []
    for lang, fl in sorted(files.items()):
        rng.shuffle(fl)
        picked, tries = 0, 0
        while picked < per_lang and tries < 200:
            tries += 1
            p, lines = fl[tries % len(fl)]
            block = 3 if picked == per_lang - 1 else 1  # last case per language: a 3-line block
            i = rng.randrange(3, len(lines) - block - 1)
            chunk = lines[i:i + block]
            if sum(good(l, lang) for l in chunk) < max(1, block - 1) or not good(chunk[0], lang):
                continue
            first = chunk[0]
            indent = first[:len(first) - len(first.lstrip())]
            prefix = "".join(lines[:i]) + indent  # cursor after the indentation, like after pressing Enter
            expected = "".join(chunk)[len(indent):].rstrip("\n")
            suffix = "\n" + "".join(lines[i + block:])
            if any(c["prefix"] == prefix for c in out):
                continue
            out.append({"id": f"{lang}-{picked + 1}", "lang": lang, "file": str(p.relative_to(ROOT)), "lines": block,
                        "prefix": prefix, "suffix": suffix, "expected": expected})
            picked += 1
    CASES.parent.mkdir(exist_ok=True)
    CASES.write_text("".join(json.dumps(c) + "\n" for c in out))
    print(f"wrote {len(out)} cases to {CASES.relative_to(ROOT)}: " +
          ", ".join(f"{l} {sum(c['lang'] == l for c in out)}" for l in sorted({c['lang'] for c in out})))


# ---------------------------------------------------------------- model calls

def post(path: str, body: dict, timeout: int = 120) -> dict:
    req = urllib.request.Request(BASE + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def load(model: str) -> None:
    subprocess.run(["lemonade", "unload"], capture_output=True)
    time.sleep(2)
    subprocess.run(["lemonade", "load", model, "--ctx-size", "4096"], capture_output=True, check=True)
    post("/completions", {"model": model, "prompt": "def add(a, b):\n    return", "max_tokens": 8, "temperature": 0})


def prompt_for(case: dict, mode: str) -> str:
    pre, suf = case["prefix"][-PREFIX_CHARS:], case["suffix"][:SUFFIX_CHARS]
    if mode == "plain":
        return pre
    return f"<|fim_prefix|>{pre}<|fim_suffix|>{suf}<|fim_middle|>"


def norm(text: str, n_lines: int) -> str:
    lines = [l.rstrip() for l in text.split("\n")]
    while lines and not lines[0].strip() and n_lines == 1:
        lines.pop(0)
    return "\n".join(lines[:n_lines]).strip()


def run_model(model: str, mode: str, cases: list[dict]) -> dict:
    load(model)
    rows = []
    for c in cases:
        t0 = time.perf_counter()
        try:
            r = post("/completions", {"model": model, "prompt": prompt_for(c, mode), "max_tokens": 128,
                                      "temperature": 0, "stop": STOP})
            text = r["choices"][0].get("text") or ""
        except Exception as e:  # noqa: BLE001
            text = f"__ERROR__ {e}"
        ms = (time.perf_counter() - t0) * 1000
        got, want = norm(text, c["lines"]), norm(c["expected"], c["lines"])
        rows.append({"id": c["id"], "lang": c["lang"], "lines": c["lines"], "ms": round(ms),
                     "exact": got == want, "similar": round(difflib.SequenceMatcher(None, got, want).ratio(), 3),
                     "got": got[:300], "want": want[:300]})
    ms = [r["ms"] for r in rows]
    return {"model": model, "mode": mode, "n": len(rows),
            "exact": sum(r["exact"] for r in rows) / len(rows), "similar": st.mean(r["similar"] for r in rows),
            "exact_1line": st.mean([r["exact"] for r in rows if r["lines"] == 1] or [0]),
            "exact_block": st.mean([r["exact"] for r in rows if r["lines"] > 1] or [0]),
            "ms_median": st.median(ms), "ms_p90": sorted(ms)[int(len(ms) * 0.9) - 1], "rows": rows}


def main() -> None:
    if "--make-cases" in sys.argv:
        make_cases()
        return
    cases = [json.loads(l) for l in CASES.read_text().splitlines()]
    results = []
    for arg in [a for a in sys.argv[1:] if not a.startswith("--")]:
        model, _, mode = arg.partition(":")
        print(f"testing {model} ({mode or 'fim'}) on {len(cases)} cases ...", flush=True)
        results.append(run_model(model, mode or "fim", cases))
    subprocess.run(["lemonade", "unload"], capture_output=True)
    out = ROOT / "logs" / "fim" / f"fim-{time.strftime('%Y%m%d-%H%M')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=1))
    langs = sorted({c["lang"] for c in cases})
    print(f"\n| Model | Mode | Exact | 1-line | 3-line | Similar | ms median | ms p90 | " + " | ".join(langs) + " |")
    print("|---|---|---|---|---|---|---|---|" + "---|" * len(langs))
    for r in sorted(results, key=lambda r: -r["exact"]):
        per = [st.mean([x["exact"] for x in r["rows"] if x["lang"] == l]) for l in langs]
        print(f"| {r['model']} | {r['mode']} | {r['exact']:.0%} | {r['exact_1line']:.0%} | {r['exact_block']:.0%} | "
              f"{r['similar']:.0%} | {r['ms_median']:.0f} | {r['ms_p90']:.0f} | " + " | ".join(f"{p:.0%}" for p in per) + " |")
    print(f"\nsaved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
