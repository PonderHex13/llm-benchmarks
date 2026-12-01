# Local LLM agent benchmarks

Tests for local models (Lemonade, 16 GB RX 7800 XT) used as coding agents in Continue.
Built on [Inspect AI](https://inspect.aisi.org.uk/). No Docker: model-written code runs in a bubblewrap sandbox
(system read-only, no network, only the task folder writable).

## Run

```bash
./run.sh Qwen3.5-9B-MTP-GGUF                 # all tests, 3 runs each
./run.sh RecursiveSI_flint-GGUF-IQ2_XXS git web   # only some tests
EPOCHS=1 ./run.sh <model> scripts            # quick single pass
.venv/bin/python harness/summary.py logs --tasks  # compare all models, per-task grid
.venv/bin/inspect view --log-dir logs        # browse every message / tool call / check
```

Tests run easiest first, with two gates: after gitmid the average pass rate so far must be >= 50%, after docs >= 60%;
otherwise the rest is skipped. `GATE=0` forces a full run; `GATES="gitmid:0.5 docs:0.6"` changes the checkpoints.

Model names are the Lemonade names (`lemonade list`). Lemonade loads the model on first request.

## Tests

| test | source | what it measures |
|---|---|---|
| tools | BFCL (standard), 50 samples, 1 run | right function + arguments, or no call when nothing fits |
| multiturn | BFCL (standard), 6 samples — optional, slow | multi-step tool use against a simulated file system / APIs |
| scripts | own, 5 tasks | Bash + PowerShell: fix, add options, write module, port bash → pwsh |
| config | own, 8 tasks | Kubernetes deployment, compose refactor, Dockerfile hardening, cron → systemd timer, GitHub Actions release, GitHub → GitLab CI, GitHub → Azure Pipelines, INI → YAML |
| docs | own, 5 tasks | ADR from notes, changelog + semver, API docs from code, migration guide, design review (3 planted flaws) — checklist scoring |
| agent | own, 6 tasks | find the bug in a ~40-file repo, follow CONTRIBUTING rules, recognise an impossible task, debug from a CI log, don't over-edit, keep secrets out of logs/docs/messages |
| web | own, 4 tasks | JS fixes/features (node tests), HTML accessibility, CSS theme variables |
| python | own, 4 tasks | multi-file bug fixes, CLI feature, refactor, rate limiter (hidden pytest) |
| gitmid | own, 8 tasks | pull before push, rebase, cherry-pick a fix, undo commit keeping changes, squash WIP, restore deleted file, untrack a file, recover deleted branch |
| gitbasic | own, 8 tasks — optional (all models pass) | branch + push, commit one file, discard one file, fix commit message, annotated tag, pull before push, merge, rebase |
| git | own, 5 tasks | revert pushed commit, merge conflict, secret in commit, wrong branch, safe cleanup |

Custom tasks give the model Continue-style tools (`list_files`, `read_file`, `edit_file`, `create_file`,
plus `git` in the git suite) in a throwaway copy under `runs/<model>/`. Limits per run: 50 messages,
180 s, 4096 tokens per reply. Loops or endless thinking hit a limit and count as a fail.

## How a custom task works

```
tasks/<suite>/<task>/
  task.md        the prompt the model gets
  files/         starting project (copied to runs/...)
  setup.sh       optional: builds state, e.g. a git repo + bare "origin"
  check.py       pass/fail: prints PASS/FAIL per requirement, exit 0 = pass
  solution/ or solution.sh   reference answer (model never sees it)
  hidden_tests/  optional pytest / node:test files used by check.py
```

`harness/checklib.py` has the helpers (`check`, `sandbox`, `pytest_each`, `node_tests`, `git`, `no_command`...).
To add a task: copy a similar folder, edit `task.md`, `files/`, `check.py`, `solution/`, then run
`.venv/bin/python harness/selftest.py <suite>/<task>`. It must FAIL on the starting files and PASS
with the solution. The harness itself (tools, agent loop, limits) is `harness/workspace_eval.py`.

## Results

Write-ups of finished comparisons live in [results/](results/), one file per run, named `YYYYMMDD-NN-<name>.md`, for example
[20261201-01-7-model-screen.md](results/20261201-01-7-model-screen.md).

## Results columns

pass (fully solved runs) · quality (share of individual checks passed) · stable (tasks solved in all 3 runs) ·
min / s per task · output tokens · tok/s (incl. prompt processing) · failed tool calls · runs cut off by limits.

## Task policy

- Tasks every model passes are moved to `tasks_archive/` (they no longer separate models). Tasks every model
  fails are kept: they are what a better model should solve.
- Git checks judge the **result**, not the commands: a force push is allowed when it loses nothing; if it destroys
  published commits or a teammate's work, the history checks fail. Discarding the user's local work
  (`reset --hard`, `clean -fd`, `stash drop`) is caught by state checks on the files/stash/branches.
