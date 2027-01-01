---
name: check
description: Quick check while working - the four types of test in parallel, then Ruff, Vulture, the layers (import-linter) and Pyright, in a short summary. Pytest arguments run only those tests.
allowed-tools: Bash(uv run python .claude/skills/check/check.py*)
---

```bash
uv run python .claude/skills/check/check.py              # every type of test + the linters
uv run python .claude/skills/check/check.py $ARGUMENTS   # only these tests (paths, -k ...), no linters
```

One line per part (PASS or FAIL, with the counts), the failing tests with their error lines, and the linters'
findings. Report that summary, not logs. The parts and the linters are at the top of `check.py`.
