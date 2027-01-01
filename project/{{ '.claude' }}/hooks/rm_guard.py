"""Claude Code hook (PreToolUse, Bash): asks the owner before any rm, except one whose every path is in Claude
Code's own temporary folder (%TEMP%/claude, where its scratchpad is), which needs no question (ADR-2).

The "ask" is here rather than as a Bash(rm *) rule because a hook's "allow" can't lift an ask rule. It reads the
text of the command, so it's a net for mistakes, not a wall: its cases are in backend/tests/security/test_rm_guard.py.
Prints a decision only for a command with rm in it.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
import tempfile

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEMP = tempfile.gettempdir()
TEMP_FOLDERS = [os.path.join(TEMP, "claude")]       # where rm deletes without a question
TEMP_NAMES = ("${TEMP}", "$TEMP", "${TMP}", "$TMP")  # Bash's (it leaves %TEMP% as it is)
# an rm anywhere in the command, in any form (sudo rm, (rm ...), \rm, /usr/bin/rm, xargs rm, rm.exe), or find -delete
RM = re.compile(r"(?<![\w.-])\\?rm(\.exe)?\s|\s-delete\b")
ONLY_RM = re.compile(r"^\s*(cd\s+(?P<cd>\"[^\"]*\"|'[^']*'|[^\s;&|]+)\s*&&\s*)?rm\s+(?P<args>.+)$", re.S)
# more than one rm: other commands, writing, running one inside, pipes, history, input, escapes
MORE = re.compile(r"[;&|<>`\n\r(){}!\\]|\$\(")
# the text of a quoted heredoc is data (a file, a commit message): an rm in it deletes nothing
QUOTED_HEREDOC = re.compile(r"<<\s*(['\"])(\w+)\1[^\n]*\n(?:.*?\n)??\2[ \t]*(?=\n|$)", re.S)


def _path(word: str, base: str) -> str | None:
    """A path of the command as an absolute path; None if it holds anything else the shell would fill in ($HOME, ~,
    `...`) or is cd's "-" (the folder before). Symbolic links aren't followed: none are made in the temporary folder."""
    if re.match(r"^/[a-zA-Z]/", word):              # Git Bash's /c/... is C:/...
        word = f"{word[1]}:{word[2:]}"
    if any(c in word for c in "$%`~") or word == "-":
        return None
    return os.path.normcase(os.path.abspath(os.path.join(base, word)))


def temp_removal(command: str, cwd: str) -> bool:
    """Only rm (after an optional cd), nothing else in the command, and every path it deletes inside TEMP_FOLDERS."""
    for name in TEMP_NAMES:
        command = command.replace(name, TEMP.replace("\\", "/"))      # shlex reads \ as an escape, as Bash does
    found = ONLY_RM.match(command)
    if not found or MORE.search(found.group("args")):
        return False
    base = cwd or PROJECT
    if found.group("cd"):
        base = _path(found.group("cd").strip("'\""), base) or ""
    try:
        words = shlex.split(found.group("args"))
    except ValueError:
        return False
    after = words.index("--") if "--" in words else len(words)       # after --, every word is a path
    targets = [word for word in words[:after] if not word.startswith("-")] + words[after + 1:]
    paths = [_path(word, base) if base else None for word in targets]
    folders = [os.path.normcase(os.path.abspath(folder)) + os.sep for folder in TEMP_FOLDERS]
    return bool(paths) and all(path and any(path.startswith(folder) for folder in folders) for path in paths)


def decide(event: dict) -> dict | None:
    if event.get("tool_name") != "Bash":
        return None
    command, cwd = (event.get("tool_input") or {}).get("command", ""), event.get("cwd") or ""
    if temp_removal(command, cwd):
        decision, reason = "allow", "Deleting Claude's own temporary files."
    elif RM.search(QUOTED_HEREDOC.sub("", command)):
        decision, reason = "ask", "Deleting files."
    else:
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                   "permissionDecisionReason": reason}}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0                        # not a hook call
    result = decide(event)
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
