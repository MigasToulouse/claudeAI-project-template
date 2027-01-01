"""The hook that asks before rm (.claude/hooks/rm_guard.py, ADR-2): what it lets through and what it asks. It reads
the text of the commands, so every way found to get past it is a case here."""
import importlib.util
import os

import pytest

FREE = {
    "a file of the scratchpad": 'rm -rf "$TEMP/claude/s/1/scratchpad/t03"',
    "several paths": "rm -f $TEMP/claude/a.txt ${TMP}/claude/b.txt",
    "after cd into the scratchpad": 'cd "$TEMP/claude/s" && rm -rf t02a t02b',
    "a glob inside the scratchpad": "rm -rf $TEMP/claude/s/t0*",
    "a path after --": "rm -rf -- $TEMP/claude/-odd-name",
}
ASKED = {
    "a file of the project": "rm notes.txt",
    "the rest of the temporary folder": 'rm -rf "$TEMP/other-project"',
    "out of the folder with ..": "rm -rf $TEMP/claude/../other-project",
    "a folder that only starts like it": "rm -rf $TEMP/claude*",
    "another variable": "rm -rf $TEMP/claude/$HOME",
    "the home folder": "rm -rf ~",
    "%TEMP%, which Bash leaves as it is": "rm -rf %TEMP%/claude/x",
    "a second command": "rm -rf $TEMP/claude/x && rm y",
    "after another command": "ls && rm -rf $TEMP/claude/x",
    "a pipe after it": "cd $TEMP/claude && rm nofile | sh -c 'rm -rf /'",
    "|| after it": "cd $TEMP/claude && rm nofile || rm -rf ~",
    "a command run inside": "rm -rf $TEMP/claude/$(echo ../..)",
    "cd - (the folder before)": "cd - && rm -rf x",
    "a path after -- out of the folder": "rm -rf $TEMP/claude/x -- -important",
    "no path": "rm -rf",
    "in brackets": "(rm y)",
    "in braces": "{ rm y; }",
    "with sudo": "sudo rm y",
    "escaped": "\\rm y",
    "by its path": "/usr/bin/rm y",
    "through xargs": "xargs rm -rf < list",
    "find -delete": "find . -name y -delete",
}


@pytest.fixture
def guard(project_root, tmp_path, monkeypatch):
    """The hook, with a pretend temporary folder."""
    spec = importlib.util.spec_from_file_location("rm_guard", project_root / ".claude" / "hooks" / "rm_guard.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "TEMP", str(tmp_path))
    monkeypatch.setattr(module, "TEMP_FOLDERS", [str(tmp_path / "claude")])
    return module


def decision(guard, command, cwd=""):
    result = guard.decide({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": cwd})
    return result["hookSpecificOutput"]["permissionDecision"] if result else None


@pytest.mark.parametrize("command", FREE.values(), ids=FREE.keys())
def test_rm_of_claudes_temporary_files_needs_no_question(guard, command):
    """rm (after an optional cd) whose every path is in Claude's temporary folder: let through without a question."""
    assert decision(guard, command) == "allow"


@pytest.mark.parametrize("command", ASKED.values(), ids=ASKED.keys())
def test_any_other_rm_asks_the_owner(guard, command):
    """rm of anything else, in any form, or with more in the command than one rm of temporary files: asked."""
    assert decision(guard, command) == "ask"


def test_a_pipe_after_rm_with_the_shell_in_the_scratchpad_is_asked(guard):
    """The shell's working folder in the scratchpad and an rm piped into another command: asked."""
    assert decision(guard, "rm nofile | sh -c 'rm -rf /'", cwd=os.path.join(guard.TEMP, "claude", "s")) == "ask"


def test_commands_without_rm_and_quoted_text_pass(guard):
    """No rm, an rm only in a quoted heredoc's text (a commit message), or another tool: no decision."""
    assert decision(guard, "ls -la") is None
    assert decision(guard, "git commit -F - <<'MSG'\nAsk before rm -rf\nMSG") is None
    assert guard.decide({"tool_name": "Edit", "tool_input": {"file_path": "rm x"}}) is None
