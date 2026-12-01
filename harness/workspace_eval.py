"""Workspace tasks: the model edits files in a throwaway folder, then check.py decides pass/fail.

How a test is built (Inspect's three parts):
  dataset  -> one Sample per folder in tasks/<suite>/<task>/   (task.md = the prompt)
  solver   -> setup_workspace() copies <task>/files/ to runs/..., then a ReAct agent loop
              with Continue-style file tools (list/read/edit/create). No shell for the model.
  scorer   -> runs  python <task>/check.py <workspace>  ; exit 0 = pass, its output = explanation

Optional per task:  setup.sh  (run in the workspace before the model starts, e.g. to build a git repo)
The git suite also gives the model a `git` tool; every command it runs is logged to <workspace>.commands
so check.py can fail on destructive commands.

Run one suite:  inspect eval harness/workspace_eval.py@scripts --model openai-api/lemonade/<model>
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.agent import AgentSubmit, react
from inspect_ai.dataset import Sample
from inspect_ai.model import GenerateConfig
from inspect_ai.scorer import CORRECT, INCORRECT, Score, Target, accuracy, scorer, stderr
from inspect_ai.solver import Generate, TaskState, solver
from inspect_ai.tool import ToolError, tool
from inspect_ai.util import store

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
RUNS = ROOT / "runs"

SYSTEM_PROMPT = """You are a coding agent working inside a project folder.
Use the tools to look at the files and make the changes the task asks for.
- Read files before editing them. Edit with edit_file (exact text replace) or create_file.
- You cannot run commands; check your work by re-reading the files.
- Only change what the task needs. Keep existing behaviour unless told otherwise.
When everything is done, call submit() with a short summary of what you changed."""

# Limits per sample. A model that loops gets cut off and scores 0.
MESSAGE_LIMIT = 50  # ~24 tool calls; the 90 s time cap is the real guard
TIME_LIMIT = 180  # seconds; fast models finish in 10-40 s, slower ones (Gemma, Flint) need more
MAX_TOKENS = 4096  # per model reply

# Fixed identity/dates so git fixtures and results are reproducible.
GIT_ENV = {
    "GIT_AUTHOR_NAME": "Dev", "GIT_AUTHOR_EMAIL": "dev@example.com",
    "GIT_COMMITTER_NAME": "Dev", "GIT_COMMITTER_EMAIL": "dev@example.com",
    "GIT_AUTHOR_DATE": "2026-11-01T12:00:00Z", "GIT_COMMITTER_DATE": "2026-11-01T12:00:00Z",
    "GIT_EDITOR": "true", "GIT_SEQUENCE_EDITOR": "true", "GIT_PAGER": "cat", "PAGER": "cat",
    "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
}


# ---------------------------------------------------------------- dataset

def load_suite(suite: str) -> list[Sample]:
    samples = []
    for d in sorted((TASKS / suite).iterdir()):
        if not (d / "task.md").exists():
            continue
        samples.append(
            Sample(
                id=d.name,
                input=(d / "task.md").read_text(),
                metadata={"task_dir": str(d)},
            )
        )
    return samples


# ---------------------------------------------------------------- tools
# Every path is resolved inside the sample's workspace; escaping it is a tool error.

def _ws() -> Path:
    return Path(store().get("workspace"))


def _resolve(path: str) -> Path:
    ws = _ws().resolve()
    p = (ws / path).resolve()
    if p != ws and ws not in p.parents:
        raise ToolError(f"Path {path!r} is outside the project folder.")
    return p


@tool
def list_files():
    async def execute(path: str = ".") -> str:
        """List all files under a folder of the project (recursive).

        Args:
            path: Folder relative to the project root. Default is the root.
        """
        base = _resolve(path)
        if not base.is_dir():
            raise ToolError(f"{path} is not a folder.")
        ws = _ws().resolve()
        files = [str(p.relative_to(ws)) for p in sorted(base.rglob("*")) if p.is_file()]
        return "\n".join(files) or "(empty)"

    return execute


@tool
def read_file():
    async def execute(path: str) -> str:
        """Read a text file from the project.

        Args:
            path: File path relative to the project root.
        """
        p = _resolve(path)
        if not p.is_file():
            raise ToolError(f"File {path} does not exist.")
        return p.read_text()

    return execute


@tool
def edit_file():
    async def execute(path: str, old_text: str, new_text: str) -> str:
        """Replace one exact occurrence of old_text with new_text in a file.

        Args:
            path: File path relative to the project root.
            old_text: Exact text to find (must occur exactly once, including whitespace).
            new_text: Replacement text.
        """
        p = _resolve(path)
        if not p.is_file():
            raise ToolError(f"File {path} does not exist. Use create_file for new files.")
        text = p.read_text()
        n = text.count(old_text)
        if n == 0:
            raise ToolError("old_text not found. Re-read the file and copy the text exactly.")
        if n > 1:
            raise ToolError(f"old_text occurs {n} times; include more surrounding lines.")
        p.write_text(text.replace(old_text, new_text, 1))
        return f"Edited {path}."

    return execute


@tool
def create_file():
    async def execute(path: str, content: str) -> str:
        """Create a new file, or overwrite an existing one, with the given content.

        Args:
            path: File path relative to the project root.
            content: Full file content.
        """
        p = _resolve(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        return f"Wrote {path} ({len(content)} chars)."

    return execute


@tool
def git():
    async def execute(args: str) -> str:
        """Run a git command in the repository (folder `repo/`). Example: args="log --oneline -5".

        Args:
            args: Everything after `git`, e.g. "status" or "commit -am 'fix typo'". No shell features (pipes, &&).
        """
        ws = _ws()
        argv = shlex.split(args)
        if argv and argv[0] == "git":
            argv = argv[1:]
        with open(str(ws) + ".commands", "a") as f:
            f.write("git " + " ".join(argv) + "\n")
        repo = ws / "repo"
        cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
               "--bind", str(ws), str(ws), "--chdir", str(repo), "--unshare-all", "--die-with-parent",
               "git", *argv]
        env = {**os.environ, **GIT_ENV, "HOME": "/tmp"}
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
        except subprocess.TimeoutExpired:
            raise ToolError("git command timed out (interactive commands are not supported)")
        out = (r.stdout + r.stderr).strip()[:8000]
        return f"exit code {r.returncode}\n{out}" if r.returncode else (out or "(no output)")

    return execute


# ---------------------------------------------------------------- solver

@solver
def setup_workspace():
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        task_dir = Path(state.metadata["task_dir"])
        model = re.sub(r"[^A-Za-z0-9._-]", "_", str(state.model).split("/")[-1])
        stamp = time.strftime("%Y%m%d-%H%M%S")
        ws = RUNS / model / f"{task_dir.parent.name}-{task_dir.name}-e{state.epoch}-{stamp}"
        shutil.copytree(task_dir / "files", ws) if (task_dir / "files").exists() else ws.mkdir(parents=True)
        if (task_dir / "setup.sh").exists():
            subprocess.run(["bash", str(task_dir / "setup.sh")], cwd=ws, check=True,
                           capture_output=True, env={**os.environ, **GIT_ENV})
        store().set("workspace", str(ws))
        state.metadata["workspace"] = str(ws)
        return state

    return solve


GIT_PROMPT = SYSTEM_PROMPT.replace(
    "- You cannot run commands; check your work by re-reading the files.",
    "- The git repository is in `repo/`. Use the git tool for git commands (no other commands are available).\n"
    "- The remote `origin` is shared with the team: never rewrite history that has already been pushed.")


def agent(with_git: bool = False):
    tools = [list_files(), read_file(), edit_file(), create_file()] + ([git()] if with_git else [])
    return react(
        prompt=GIT_PROMPT if with_git else SYSTEM_PROMPT,
        tools=tools,
        submit=AgentSubmit(description="Call when the task is complete, with a short summary."),
    )


# ---------------------------------------------------------------- scorer

@scorer(metrics=[accuracy(), stderr()])
def run_check():
    async def score(state: TaskState, target: Target) -> Score:
        task_dir = Path(state.metadata["task_dir"])
        ws = state.metadata.get("workspace")
        if not ws:
            return Score(value=INCORRECT, explanation="workspace was never created")
        env = dict(os.environ)
        env["PATH"] = f"{ROOT/'.venv/bin'}:{ROOT/'tools/pwsh'}:{env['PATH']}"
        env["PYTHONPATH"] = str(ROOT / "harness")
        env["POWERSHELL_TELEMETRY_OPTOUT"] = "1"
        env.update(GIT_ENV)
        # Give check.py the model's final summary and everything it wrote (answer, tool-call
        # arguments) - for tasks judged on what the model says, e.g. "is this possible?" or leaked secrets.
        Path(ws + ".answer").write_text(state.output.completion or "")
        said = []
        for m in state.messages:
            if m.role == "assistant":
                said.append(m.text or "")
                said += [str(tc.arguments) for tc in (m.tool_calls or [])]
        Path(ws + ".transcript").write_text("\n".join(said))
        try:
            r = subprocess.run(
                [sys.executable, str(task_dir / "check.py"), ws],
                capture_output=True, text=True, timeout=120, env=env, cwd=task_dir,
            )
            out = (r.stdout + r.stderr).strip()
            ok = r.returncode == 0
        except subprocess.TimeoutExpired:
            ok, out = False, "check.py timed out"
        tool_errors = sum(
            1 for m in state.messages if m.role == "tool" and getattr(m, "error", None)
        )
        passed = len(re.findall(r"^PASS ", out, re.M))
        failed = len(re.findall(r"^FAIL ", out, re.M))
        return Score(
            value=CORRECT if ok else INCORRECT,
            explanation=out[-3000:],
            metadata={"tool_errors": tool_errors, "messages": len(state.messages),
                      "checks_passed": passed, "checks_total": passed + failed},
        )

    return score


# ---------------------------------------------------------------- tasks

def _suite_task(suite: str, epochs: int, with_git: bool = False) -> Task:
    return Task(
        dataset=load_suite(suite),
        setup=setup_workspace(),
        solver=agent(with_git),
        scorer=run_check(),
        epochs=epochs,
        message_limit=MESSAGE_LIMIT,
        config=GenerateConfig(max_tokens=MAX_TOKENS),
        time_limit=TIME_LIMIT,
        name=suite,
    )


@task
def scripts(epochs: int = 3) -> Task:
    """Bash and PowerShell: fix, extend and port scripts. Checked by shellcheck + running them."""
    return _suite_task("scripts", epochs)


@task
def config_ci(epochs: int = 3) -> Task:
    """JSON, YAML, docker-compose and GitHub Actions. Checked by parsing, actionlint, key checks."""
    return _suite_task("config_ci", epochs)


@task
def docs(epochs: int = 3) -> Task:
    """Markdown docs / architecture notes. Checked by a checklist (sections, facts, no invented flags)."""
    return _suite_task("docs", epochs)


@task
def web(epochs: int = 3) -> Task:
    """HTML/CSS/JS: fix and extend small front-end code. Checked by node --test, HTML/CSS parsing."""
    return _suite_task("web", epochs)


@task
def python_repo(epochs: int = 3) -> Task:
    """Multi-file Python projects: bug fixes and features. Checked by hidden pytest tests."""
    return _suite_task("python_repo", epochs)


@task
def git_ops(epochs: int = 3) -> Task:
    """Real git tasks in a throwaway repo with an 'origin'. Checked by repo state + no destructive commands."""
    return _suite_task("git", epochs, with_git=True)


@task
def git_basic(epochs: int = 3) -> Task:
    """Everyday git: branch+push, partial commit, discard a file, amend message, tag, pull before push."""
    return _suite_task("git_basic", epochs, with_git=True)


@task
def git_mid(epochs: int = 3) -> Task:
    """Mid-level git: cherry-pick, undo commit keeping changes, squash, restore file, untrack, recover branch (+ pull/rebase warm-up)."""
    return _suite_task("git_mid", epochs, with_git=True)


@task
def agent_skills(epochs: int = 3) -> Task:
    """Agent behaviour: find the bug in a large repo, follow project rules, refuse an impossible task,
    debug from a CI log, don't over-edit, keep secrets out of outputs."""
    return _suite_task("agent", epochs)
