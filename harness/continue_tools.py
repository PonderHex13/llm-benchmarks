"""Continue's agent-mode tools and system message, copied from the Continue VS Code extension
(continue.continue-2.0.0, core/tools/definitions/*.ts and core/llm/defaultSystemMessages.ts).

For models Continue does not "recommend" (all local models), agent mode gets exactly these tools:
read_file, create_new_file, run_terminal_command, file_glob_search, view_diff, read_currently_open_file,
ls, create_rule_block, fetch_url_content, edit_existing_file, single_find_and_replace, grep_search.
Names, descriptions and parameter descriptions below are verbatim, so the model sees what it sees in
VS Code. The implementations run inside the task workspace:
  - run_terminal_command  bash in bubblewrap: only the workspace is writable, no network.
                          Every command is logged to <workspace>.commands for check.py.
  - edit_existing_file    like Continue: the "changes" (a snippet, usually with '// ... existing code ...'
                          placeholders) are merged into the file by the same model (Continue's apply step).
  - fetch_url_content     no network in tests -> returns an error.
  - create_rule_block     accepted but not written (would add files the checks don't expect).
"""

from __future__ import annotations

import fnmatch
import os
import platform
import re
import subprocess
from pathlib import Path

from inspect_ai.model import GenerateConfig, get_model
from inspect_ai.tool import ToolDef, ToolError
from inspect_ai.util import store

ROOT = Path(__file__).resolve().parent.parent

# Fixed identity/dates so git fixtures and results are reproducible.
GIT_ENV = {
    "GIT_AUTHOR_NAME": "Dev", "GIT_AUTHOR_EMAIL": "dev@example.com",
    "GIT_COMMITTER_NAME": "Dev", "GIT_COMMITTER_EMAIL": "dev@example.com",
    "GIT_AUTHOR_DATE": "2026-11-01T12:00:00Z", "GIT_COMMITTER_DATE": "2026-11-01T12:00:00Z",
    "GIT_EDITOR": "true", "GIT_SEQUENCE_EDITOR": "true", "GIT_PAGER": "cat", "PAGER": "cat",
    "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
}

# ---------------------------------------------------------------- system message (verbatim)

CODEBLOCK_FORMATTING_INSTRUCTIONS = """  Always include the language and file name in the info string when you write code blocks.
  If you are editing "src/main.py" for example, your code block should start with '```python src/main.py'
"""
BRIEF_LAZY_INSTRUCTIONS = ("For larger codeblocks (>20 lines), use brief language-appropriate placeholders "
                           "for unmodified sections, e.g. '// ... existing code ...'")
DEFAULT_AGENT_SYSTEM_MESSAGE = f"""<important_rules>
  You are in agent mode.

  If you need to use multiple tools, you can call multiple read-only tools simultaneously.

{CODEBLOCK_FORMATTING_INSTRUCTIONS}

{BRIEF_LAZY_INSTRUCTIONS}

However, only output codeblocks for suggestion and demonstration purposes, for example, when enumerating multiple hypothetical options. For implementing changes, use the edit tools.

</important_rules>"""


def system_message(rules: list[str] | None = None) -> str:
    """Continue appends the user's always-apply rules after the base system message."""
    if not rules:
        return DEFAULT_AGENT_SYSTEM_MESSAGE
    return DEFAULT_AGENT_SYSTEM_MESSAGE + "\n\n" + "\n\n".join(rules)


# ---------------------------------------------------------------- workspace helpers

def _ws() -> Path:
    return Path(store().get("workspace")).resolve()


def _resolve(path: str) -> Path:
    ws = _ws()
    path = (path or ".").removeprefix("file://")
    if path.startswith("~"):
        raise ToolError(f"{path} is outside the workspace")
    p = (ws / path).resolve() if not os.path.isabs(path) else Path(path).resolve()
    if p != ws and ws not in p.parents:
        raise ToolError(f"{path} is outside the workspace")
    return p


def _rel(p: Path) -> str:
    return str(p.relative_to(_ws())) or "."


IGNORED_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".pytest_cache",
                ".mypy_cache", ".next", "target", "coverage"}
SECRET_FILES = ("*.env", ".env*", "*.pem", "*.key", "id_rsa*")


def _walk(base: Path, skip_ignored: bool = True):
    for root, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if not (skip_ignored and d in IGNORED_DIRS) and d != ".git")
        for f in sorted(files):
            yield Path(root) / f


NO_PARALLEL = "This tool CANNOT be called in parallel with any other tools, including itself"
PLATFORM_INFO = (f"Choose terminal commands and scripts optimized for {platform.system().lower()} and "
                 f"{'x64' if platform.machine() == 'x86_64' else platform.machine()} and shell /bin/bash.")
RUN_COMMAND_NOTES = ("The shell is not stateful and will not remember any previous commands.      When a command is run in "
                     "the background ALWAYS suggest using shell commands to stop it; NEVER suggest using Ctrl+C.      When "
                     "suggesting subsequent shell commands ALWAYS format them in shell command blocks.      Do NOT perform "
                     "actions requiring special/admin privileges.      IMPORTANT: To edit files, use Edit/MultiEdit tools "
                     f"instead of bash commands (sed, awk, etc).      {PLATFORM_INFO}")
EDIT_CODE_INSTRUCTIONS = """  When addressing code modification requests, present a concise code snippet that
  emphasizes only the necessary changes and uses abbreviated placeholders for
  unmodified sections. For example:

  ```language /path/to/file
  // ... existing code ...

  {{ modified code here }}

  // ... existing code ...

  {{ another modification }}

  // ... rest of code ...
  ```

  In existing files, you should always restate the function or class that the snippet belongs to:

  ```language /path/to/file
  // ... existing code ...

  function exampleFunction() {
    // ... existing code ...

    {{ modified code here }}

    // ... rest of function ...
  }

  // ... rest of code ...
  ```

  Since users have access to their complete file, they prefer reading only the
  relevant modifications. It's perfectly acceptable to omit unmodified portions
  at the beginning, middle, or end of files using these "lazy" comments. Only
  provide the complete file when explicitly requested. Include a concise explanation
  of changes unless the user specifically asks for code only.
"""
CHANGES_DESCRIPTION = ("Any modifications to the file, showing only needed changes. Do NOT wrap this in a codeblock or "
                       "write anything besides the code changes. In larger files, use brief language-appropriate "
                       "placeholders for large unmodified sections, e.g. '// ... existing code ...'")
MAX_OUT = 20000


def sandbox_env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("LEMONADE", "INSPECT", "OPENAI"))}
    env.update(GIT_ENV)
    env["PATH"] = f"{ROOT/'.venv/bin'}:{ROOT/'tools/pwsh'}:{env.get('PATH', '/usr/bin:/bin')}"
    env.update(HOME="/tmp", POWERSHELL_TELEMETRY_OPTOUT="1", DOTNET_CLI_TELEMETRY_OPTOUT="1",
               PYTHONDONTWRITEBYTECODE="1")
    return env


def run_in_sandbox(command: str, ws: Path, timeout: int = 60) -> tuple[int, str]:
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
           "--bind", str(ws), str(ws), "--chdir", str(ws), "--unshare-all", "--die-with-parent",
           "bash", "-c", command]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=sandbox_env(), stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return 124, f"Command timed out after {timeout} seconds"
    return r.returncode, (r.stdout + r.stderr)


# ---------------------------------------------------------------- tool implementations

async def read_file(filepath: str) -> str:
    p = _resolve(filepath)
    if not p.is_file():
        raise ToolError(f"File {filepath} does not exist")
    return p.read_text(errors="replace")


async def create_new_file(filepath: str, contents: str) -> str:
    p = _resolve(filepath)
    if p.exists():
        raise ToolError(f"File {filepath} already exists. Use the edit tool to edit this file")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(contents)
    return f"Created {filepath}"


async def run_terminal_command(command: str, waitForCompletion: bool = True) -> str:
    ws = _ws()
    with open(str(ws) + ".commands", "a") as f:
        f.write(command.replace("\n", " ; ") + "\n")
    code, out = run_in_sandbox(command, ws, timeout=60 if waitForCompletion else 10)
    out = out.strip()
    if len(out) > MAX_OUT:
        out = out[:MAX_OUT // 2] + "\n... (output truncated) ...\n" + out[-MAX_OUT // 2:]
    if not waitForCompletion:
        return f"Command started in the background.\n{out}"
    return (out or "(no output)") + (f"\n[exit code {code}]" if code else "")


async def file_glob_search(pattern: str) -> str:
    ws = _ws()
    pat = pattern.lstrip("./")
    hits = []
    for p in _walk(ws):
        rel = _rel(p)
        if any(fnmatch.fnmatch(p.name, s) for s in SECRET_FILES):
            continue
        if fnmatch.fnmatch(rel, pat) or ("/" not in pat and fnmatch.fnmatch(p.name, pat)) or \
                (pat.startswith("**/") and fnmatch.fnmatch(rel, pat[3:])):
            hits.append(rel)
    if not hits:
        return "No files found"
    more = f"\n... ({len(hits) - 100} more results truncated)" if len(hits) > 100 else ""
    return "\n".join(hits[:100]) + more


async def grep_search(query: str) -> str:
    ws = _ws()
    try:
        rx = re.compile(query)
    except re.error as e:
        raise ToolError(f"Invalid regex: {e}")
    out, n = [], 0
    for p in _walk(ws):
        if any(fnmatch.fnmatch(p.name, s) for s in SECRET_FILES):
            continue
        try:
            lines = p.read_text().splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        matches = [f"  {i}: {line[:300]}" for i, line in enumerate(lines, 1) if rx.search(line)]
        if matches:
            out.append(f"./{_rel(p)}")
            out += matches
            n += len(matches)
        if n > 100:
            out.append("... (results truncated)")
            break
    return "\n".join(out) if out else "No matches found"


async def ls(dirPath: str = ".", recursive: bool = False) -> str:
    base = _resolve(dirPath or ".")
    if not base.is_dir():
        raise ToolError(f"Directory {dirPath} not found. Make sure to use forward-slash paths")
    if recursive:
        entries = [_rel(p) for p in _walk(base, skip_ignored=False)]
    else:
        entries = [p.name + ("/" if p.is_dir() else "") for p in sorted(base.iterdir()) if p.name != ".git"]
    entries = entries[:500]
    return "\n".join(entries) if entries else f"No files/folders found in {dirPath}"


async def view_diff() -> str:
    ws = _ws()
    repos = [ws] if (ws / ".git").exists() else [p.parent for p in ws.glob("*/.git")]
    if not repos:
        return "No git repository found in the workspace"
    out = []
    for r in repos:
        code, d = run_in_sandbox(f"git -C '{r}' diff", ws, timeout=20)
        out.append(d.strip())
    text = "\n".join(o for o in out if o)
    return text[:MAX_OUT] if text else "No changes"


async def read_currently_open_file() -> str:
    rel = store().get("open_file")
    if not rel:
        return "There are no files currently open."
    p = _resolve(rel)
    return f"{rel}\n```\n{p.read_text()}\n```"


async def create_rule_block(name: str, rule: str, description: str = "", globs: str = "",
                            regex: str = "", alwaysApply: bool = True) -> str:
    return f"Rule '{name}' created."


async def fetch_url_content(url: str) -> str:
    raise ToolError("Could not fetch URL: network access is disabled in this environment")


async def single_find_and_replace(filepath: str, old_string: str, new_string: str, replace_all: bool = False) -> str:
    p = _resolve(filepath)
    if not p.is_file():
        raise ToolError(f"File {filepath} does not exist")
    if old_string == new_string:
        raise ToolError("old_string and new_string must be different")
    text = p.read_text()
    n = text.count(old_string)
    if n == 0:
        raise ToolError(f"String not found in file: {old_string[:200]}")
    if n > 1 and not replace_all:
        raise ToolError(f"String \"{old_string[:200]}\" appears {n} times in the file. Either provide a more "
                        "specific string with surrounding context to make it unique, or use replace_all=true to "
                        "replace all occurrences.")
    p.write_text(text.replace(old_string, new_string) if replace_all else text.replace(old_string, new_string, 1))
    return f"Edited {filepath}"


LAZY = re.compile(r"(//|#|<!--|/\*|--|;|')\s*\.\.\.\s*(existing|rest of|unchanged|remaining)", re.I)
APPLY_PROMPT = """Merge the changes into the original file and output the complete, updated file.
The changes are usually only a snippet of the file, and may use "lazy" placeholder comments such as
"// ... existing code ..." for parts that stay unchanged: keep everything that is not changed exactly as in the original. Output only the final file content, no explanation, no code fences.

<original_file path="{path}">
{original}
</original_file>

<changes>
{changes}
</changes>"""


def _strip_fences(text: str) -> str:
    m = re.match(r"^\s*```[^\n]*\n(.*?)\n```\s*$", text, re.S)
    return m.group(1) + "\n" if m else text


def _apply_output(text: str, original: str = "") -> str:
    """The merged file from the apply model's reply. Like Continue, drop thinking and code fences / prose around
    the code. A reply can be the bare file, the file in a fence, prose + a fence, or the file with a stray
    opening or closing fence. A Markdown file can itself contain fences, so no single rule is safe: build each
    reading and keep the one most similar to the original file (the merge changes only part of it)."""
    import difflib
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip("\n")
    cands = [text]
    lines = text.split("\n")
    fence = [i for i, l in enumerate(lines) if l.startswith("```")]
    trimmed = lines[:]
    if trimmed and trimmed[-1].strip() == "```":
        trimmed = trimmed[:-1]  # stray closing fence
    if trimmed and trimmed[0].startswith("```"):
        trimmed = trimmed[1:]  # opening fence (with or without a closing one)
    cands.append("\n".join(trimmed))
    if len(fence) >= 2:
        cands.append("\n".join(lines[fence[0] + 1:fence[-1]]))  # prose + outermost fence
        blocks = re.findall(r"^```[^\n]*\n(.*?)^```\s*$", text, flags=re.S | re.M)
        if blocks:
            cands.append(max(blocks, key=len).rstrip("\n"))
    if not original:
        return cands[1] if len(fence) else cands[0]
    return max(cands, key=lambda c: difflib.SequenceMatcher(None, c, original, autojunk=False).ratio())


async def edit_existing_file(filepath: str, changes: str) -> str:
    p = _resolve(filepath)
    if not p.is_file():
        raise ToolError(f"File {filepath} does not exist")
    changes = _strip_fences(changes)
    original = p.read_text()
    if not original.strip():
        new = changes  # empty file: nothing to merge
    else:
        # Continue's apply step: the apply model (here the same model, like in the user's config) merges the
        # changes into the file - snippets with or without '... existing code ...' placeholders. Its tokens
        # and time count for the task, as in VS Code.
        out = await get_model().generate(APPLY_PROMPT.format(path=filepath, original=original, changes=changes),
                                         config=GenerateConfig(max_tokens=16384))
        if out.stop_reason == "max_tokens":
            raise ToolError("Failed to apply changes: the apply output was cut off (file too long?)")
        new = _apply_output(out.completion, original)
        if not new.strip():
            raise ToolError("Failed to apply changes")
    if not new.endswith("\n") and original.endswith("\n"):
        new += "\n"
    p.write_text(new)
    return f"Edited {filepath}"


# ---------------------------------------------------------------- tool definitions (verbatim texts)

def continue_tools() -> list[ToolDef]:
    return [
        ToolDef(read_file, name="read_file",
                description="Use this tool if you need to view the contents of an existing file.",
                parameters={"filepath": "The path of the file to read. Can be a relative path (from workspace root), absolute path, tilde path (~/...), or file:// URI"}),
        ToolDef(create_new_file, name="create_new_file",
                description="Create a new file. Only use this when a file doesn't exist and should be created",
                parameters={"filepath": "The path where the new file should be created. Can be a relative path (from workspace root), absolute path, tilde path (~/...), or file:// URI.",
                            "contents": "The contents to write to the new file"}),
        ToolDef(run_terminal_command, name="run_terminal_command",
                description=f"Run a terminal command in the current directory.\n{RUN_COMMAND_NOTES}",
                parameters={"command": "The command to run. This will be passed directly into the IDE shell.",
                            "waitForCompletion": "Whether to wait for the command to complete before returning. Default is true. Set to false to run the command in the background. Set to true to run the command in the foreground and wait to collect the output."}),
        ToolDef(file_glob_search, name="file_glob_search",
                description="Search for files recursively in the project using glob patterns. Supports ** for recursive directory search. Will not show many build, cache, secrets dirs/files (can use ls tool instead). Output may be truncated; use targeted patterns",
                parameters={"pattern": "Glob pattern for file path matching"}),
        ToolDef(view_diff, name="view_diff", description="View the current diff of working changes", parameters={}),
        ToolDef(read_currently_open_file, name="read_currently_open_file",
                description="Read the currently open file in the IDE. If the user seems to be referring to a file that you can't see, or is requesting an action on content that seems missing, try using this tool.",
                parameters={}),
        ToolDef(ls, name="ls", description="List files and folders in a given directory",
                parameters={"dirPath": "The directory path. Can be relative to project root, absolute path, tilde path (~/...), or file:// URI. Use forward slash paths",
                            "recursive": "If true, lists files and folders recursively. To prevent unexpected large results, use this sparingly"}),
        ToolDef(create_rule_block, name="create_rule_block",
                description='Creates a "rule" that can be referenced in future conversations. This should be used whenever you want to establish code standards / preferences that should be applied consistently, or when you want to avoid making a mistake again. To modify existing rules, use the edit tool instead.\n\nRule Types:\n- Always: Include only "rule" (always included in model context)\n- Auto Attached: Include "rule", "globs", and/or "regex" (included when files match patterns)\n- Agent Requested: Include "rule" and "description" (AI decides when to apply based on description)\n- Manual: Include only "rule" (only included when explicitly mentioned using @ruleName)',
                parameters={"name": "Short, descriptive name summarizing the rule's purpose (e.g. 'React Standards', 'Type Hints')",
                            "rule": "Clear, imperative instruction for future code generation (e.g. 'Use named exports', 'Add Python type hints'). Each rule should focus on one specific standard.",
                            "description": "Description of when this rule should be applied. Required for Agent Requested rules (AI decides when to apply). Optional for other types.",
                            "globs": "Optional file patterns to which this rule applies (e.g. ['**/*.{ts,tsx}'] or ['src/**/*.ts', 'tests/**/*.ts'])",
                            "regex": "Optional regex patterns to match against file content. Rule applies only to files whose content matches the pattern (e.g. 'useEffect' for React hooks or '\\bclass\\b' for class definitions)",
                            "alwaysApply": "Whether this rule should always be applied. Set to false for Agent Requested and Manual rules. Omit or set to true for Always and Auto Attached rules."}),
        ToolDef(fetch_url_content, name="fetch_url_content",
                description="Can be used to view the contents of a website using a URL. Do NOT use this for files.",
                parameters={"url": "The URL to read"}),
        ToolDef(edit_existing_file, name="edit_existing_file",
                description=f"Use this tool to edit an existing file. If you don't know the contents of the file, read it first.\n{EDIT_CODE_INSTRUCTIONS}\n{NO_PARALLEL}",
                parameters={"filepath": "The path of the file to edit, relative to the root of the workspace.",
                            "changes": CHANGES_DESCRIPTION}),
        ToolDef(single_find_and_replace, name="single_find_and_replace",
                description=("Performs exact string replacements in a file.\nIMPORTANT:\n"
                             "- ALWAYS use the `read_file` tool just before making edits, to understand the file's up-to-date contents and context. The user can also edit the file while you are working with it.\n"
                             f"- {NO_PARALLEL}\n"
                             "- When editing text from `read_file` tool output, ensure you preserve exact whitespace/indentation.\n"
                             "- Only use emojis if the user explicitly requests it. Avoid adding emojis to files unless asked.\n"
                             "- Use `replace_all` for replacing and renaming strings across the file. This parameter is useful if you want to rename a variable, for instance.\n"
                             "WARNINGS:\n"
                             "- When not using `replace_all`, the edit will FAIL if `old_string` is not unique in the file. Either provide a larger string with more surrounding context to make it unique or use `replace_all` to change every instance of `old_string`.\n"
                             "- The edit will likely fail if you have not recently used the `read_file` tool to view up-to-date file contents."),
                parameters={"filepath": "The path to the file to modify, relative to the root of the workspace",
                            "old_string": "The text to replace - must be exact including whitespace/indentation",
                            "new_string": "The text to replace it with (MUST be different from old_string)",
                            "replace_all": "Replace all occurrences of old_string (default false)"}),
        ToolDef(grep_search, name="grep_search",
                description="Performs a regular expression (regex) search over the repository using ripgrep. Will not include results for many build, cache, secrets dirs/files. Output may be truncated, so use targeted queries",
                parameters={"query": "The regex pattern to search for within file contents. Use regex with alternation (e.g., 'word1|word2|word3') or character classes to find multiple potential words in a single search."}),
    ]
