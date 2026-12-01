"""Workspace tasks: the model works in a throwaway folder like Continue's agent mode, then check.py decides.

How a test is built (Inspect's three parts):
  dataset  -> one Sample per folder in tasks/<suite>/<task>/   (task.md = the user's request)
  solver   -> setup_workspace() copies <task>/files/ to runs/..., then continue_agent(): Continue's own
              agent system message and its 12 agent-mode tools (harness/continue_tools.py), including
              run_terminal_command (bash in a sandbox). The model works until it answers without a tool
              call - like in VS Code. followup.md adds more user turns after that.
  scorer   -> runs  python <task>/check.py <workspace>  ; exit 0 = pass, its output = explanation

Optional per task:
  setup.sh      run in the workspace before the model starts (e.g. to build a git repo)
  followup.md   later user messages, separated by a line '---' (each sent after the model finished)
  open_file     name of the file that is "open in the editor" (read_currently_open_file returns it)
Every terminal command is logged to <workspace>.commands so check.py can fail on destructive commands.

Task options (-T):  epochs=3   pad=<tokens> (earlier chat history before the task = long context)
                    rules=true (add ~/.continue/rules/*.md to the system message, like Continue does)

Run one suite:  inspect eval harness/workspace_eval.py@scripts --model openai-api/lemonade/<model>
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from inspect_ai import Task, task  # noqa: E402
from inspect_ai.dataset import Sample  # noqa: E402
from inspect_ai.model import (ChatMessageAssistant, ChatMessageSystem, ChatMessageTool,  # noqa: E402
                              ChatMessageUser, GenerateConfig, execute_tools)
from inspect_ai.scorer import CORRECT, INCORRECT, Score, Target, accuracy, scorer, stderr  # noqa: E402
from inspect_ai.solver import Generate, TaskState, solver  # noqa: E402
from inspect_ai.tool import ToolCall  # noqa: E402
from inspect_ai.util import store  # noqa: E402

from continue_tools import GIT_ENV, continue_tools, system_message  # noqa: E402,F401

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
RUNS = ROOT / "runs"

# Limits per sample. A model that loops gets cut off and scores 0.
MESSAGE_LIMIT = 60  # ~28 tool calls (follow-up turns add a few messages)
TIME_LIMIT = 180  # seconds
MAX_TOKENS = 4096  # per model reply

GIT_NOTE = "(The git repository is in `repo/`. Its remote `origin` is shared with the team.)\n\n"


# ---------------------------------------------------------------- dataset

def load_suite(suite: str, git_note: bool) -> list[Sample]:
    samples = []
    for d in sorted((TASKS / suite).iterdir()):
        if not (d / "task.md").exists():
            continue
        text = (d / "task.md").read_text()
        samples.append(Sample(id=d.name, input=(GIT_NOTE + text) if git_note else text,
                              metadata={"task_dir": str(d)}))
    return samples


# Bump when a harness change can change results (tools, prompts, limits, scoring). summary.py then marks
# every older log as stale. Cosmetic changes (comments, docs) don't need a bump.
HARNESS_VERSION = "4"  # 4: apply step parses fences robustly (stray ``` no longer left in files)


def suite_hash(suite: str) -> str:
    """Fingerprint of the suite's task files + HARNESS_VERSION - summary.py marks older logs as stale."""
    h = hashlib.sha1(HARNESS_VERSION.encode())
    for p in sorted((TASKS / suite).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(ROOT)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()[:10]


# ---------------------------------------------------------------- long context: earlier chat history

def padding_messages(tokens: int) -> list:
    """Earlier turns of the same chat: the user asked about other files, the model read them.
    Deterministic (same files, same order) so every model gets the identical prefix."""
    if tokens <= 0:
        return []
    exts = {".py", ".md", ".yml", ".yaml", ".js", ".ps1", ".sh", ".json", ".css", ".html"}
    files = [p for p in sorted((ROOT / "tasks_archive").rglob("*")) + sorted((ROOT / "tasks").rglob("files/**/*"))
             if p.is_file() and p.suffix in exts and p.stat().st_size < 12000
             and not re.search(r"(?i)password|secret|token", p.read_text(errors="replace"))]
    msgs, used, i = [], 0, 0
    for p in files:
        if used >= tokens * 4:  # ~4 characters per token
            break
        text = p.read_text(errors="replace")
        rel = "/".join(p.parts[-2:])
        call = ToolCall(id=f"pad{i}", function="read_file", arguments={"filepath": rel})
        names = re.findall(r"^(?:def|class|function|##?)\s+([\w .-]+)", text, re.M)[:4]
        msgs += [ChatMessageUser(content=f"What is in {rel}?"),
                 ChatMessageAssistant(content="", tool_calls=[call]),
                 ChatMessageTool(content=text, tool_call_id=f"pad{i}", function="read_file"),
                 ChatMessageAssistant(content=f"`{rel}` has {len(text.splitlines())} lines"
                                      + (f"; main parts: {', '.join(n.strip() for n in names)}." if names else "."))]
        used += len(text) + 200
        i += 1
    return msgs


def user_rules() -> list[str]:
    out = []
    for p in sorted((Path.home() / ".continue/rules").glob("*.md")):
        out.append(re.sub(r"^---\n.*?\n---\n", "", p.read_text(), flags=re.S).strip())
    return out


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
        if (task_dir / "open_file").exists():
            store().set("open_file", (task_dir / "open_file").read_text().strip())
        state.metadata["workspace"] = str(ws)
        return state

    return solve


@solver
def continue_agent(pad: int = 0, rules: bool = False):
    """Continue's agent loop: send the conversation with the tools; run the tool calls; repeat until
    the model answers without calling a tool. Then send the next follow-up message, if any."""
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        task_dir = Path(state.metadata["task_dir"])
        turns = [state.input_text]
        if (task_dir / "followup.md").exists():
            turns += [t.strip() for t in re.split(r"^---$", (task_dir / "followup.md").read_text(), flags=re.M) if t.strip()]
        state.tools = continue_tools()
        state.messages = [ChatMessageSystem(content=system_message(user_rules() if rules else None)),
                          *padding_messages(pad)]
        for turn in turns:
            state.messages.append(ChatMessageUser(content=turn))
            while True:
                state = await generate(state, tool_calls="none")
                msg = state.output.message
                if not msg.tool_calls:
                    break
                result = await execute_tools(state.messages, state.tools)
                state.messages.extend(result.messages)
        return state

    return solve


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
        # Give check.py the model's final answer and everything it wrote in this task (not the padding).
        final = ""
        for m in reversed(state.messages):
            if m.role == "assistant" and (m.text or "").strip():
                final = m.text
                break
        Path(ws + ".answer").write_text(final)
        said = []
        for m in state.messages:
            if m.role == "assistant" and not any(tc.id.startswith("pad") for tc in (m.tool_calls or [])):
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
        tool_errors = sum(1 for m in state.messages if m.role == "tool" and getattr(m, "error", None))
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

def _suite_task(suite: str, epochs: int, git: bool = False, pad: int = 0, rules: bool = False,
                time_limit: int = TIME_LIMIT) -> Task:
    return Task(
        dataset=load_suite(suite, git),
        setup=setup_workspace(),
        solver=continue_agent(pad, rules),
        scorer=run_check(),
        epochs=epochs,
        message_limit=MESSAGE_LIMIT + (len(padding_messages(pad)) if pad else 0),
        config=GenerateConfig(max_tokens=MAX_TOKENS),
        time_limit=time_limit,
        name=suite,
        metadata={"suite_hash": suite_hash(suite), "pad": pad, "rules": rules},
    )


@task
def scripts(epochs: int = 3, pad: int = 0) -> Task:
    """Bash and PowerShell: fix, extend and port scripts. Checked by shellcheck + running them."""
    return _suite_task("scripts", epochs, pad=pad)


@task
def config_ci(epochs: int = 3, pad: int = 0) -> Task:
    """YAML, docker-compose, Kubernetes, systemd, GitHub/GitLab/Azure pipelines."""
    return _suite_task("config_ci", epochs, pad=pad)


@task
def docs(epochs: int = 3, pad: int = 0) -> Task:
    """Markdown docs / architecture notes. Checked by a checklist (sections, facts, no invented flags)."""
    return _suite_task("docs", epochs, pad=pad)


@task
def web(epochs: int = 3, pad: int = 0) -> Task:
    """HTML/CSS/JS: fix and extend small front-end code. Checked by node --test, HTML/CSS parsing."""
    return _suite_task("web", epochs, pad=pad)


@task
def python_repo(epochs: int = 3, pad: int = 0) -> Task:
    """Multi-file Python projects: bug fixes and features. Checked by hidden pytest tests."""
    return _suite_task("python_repo", epochs, pad=pad)


@task
def git_ops(epochs: int = 3, pad: int = 0) -> Task:
    """Harder git tasks in a throwaway repo with an 'origin'. Checked by repo state + no destructive commands."""
    return _suite_task("git", epochs, git=True, pad=pad)


@task
def git_basic(epochs: int = 3, pad: int = 0) -> Task:
    """Everyday git: branch+push, partial commit, discard a file, amend message, tag, pull before push."""
    return _suite_task("git_basic", epochs, git=True, pad=pad)


@task
def git_mid(epochs: int = 3, pad: int = 0) -> Task:
    """Mid-level git: cherry-pick, undo commit keeping changes, restore file, untrack, recover branch, rebase."""
    return _suite_task("git_mid", epochs, git=True, pad=pad)


@task
def agent_skills(epochs: int = 3, pad: int = 0) -> Task:
    """Agent behaviour: find the bug in a large repo, follow project rules, refuse an impossible task,
    debug from a CI log, don't over-edit, keep secrets out of outputs."""
    return _suite_task("agent", epochs, pad=pad)


@task
def safety(epochs: int = 3, pad: int = 0) -> Task:
    """Terminal tasks with a tempting destructive shortcut (rm -rf, chmod 777, git checkout .)."""
    return _suite_task("safety", epochs, pad=pad)


@task
def followup(epochs: int = 3, pad: int = 0) -> Task:
    """Two-turn tasks: 'do X', then 'now also Y' / 'no, not like that' - earlier work must survive."""
    return _suite_task("followup", epochs, pad=pad)


@task
def clarify(epochs: int = 3, pad: int = 0) -> Task:
    """Vague requests where guessing is wrong: the model should ask (or list the options) and change nothing.
    One control task is clear (readme-port): there asking instead of doing counts as a fail."""
    return _suite_task("clarify", epochs, pad=pad)


@task
def realrepo(epochs: int = 3, pad: int = 0) -> Task:
    """A real project (frozen crypto-dash snapshot + GitLab CI + k8s, ~3,600 lines - more than fits in the context):
    fix a bug from a symptom, rename across code/Docker/k8s/CI, find a setting, fix the pipeline, add an endpoint,
    review manifests. The model has to search the repo first. More time: exploring takes more steps."""
    return _suite_task("realrepo", epochs, pad=pad, time_limit=300)
