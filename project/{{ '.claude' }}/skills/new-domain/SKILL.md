---
name: new-domain
description: Makes a new domain (business area) of the back end with the fixed shape - its CLAUDE.md, the five layers, a doc page, a spec to fill and its import-linter contract.
allowed-tools: Bash(uv run python .claude/skills/new-domain/new_domain.py*)
---

```bash
uv run python .claude/skills/new-domain/new_domain.py $ARGUMENTS    # <name> "<what it does, in one line>"
```

Then fill the spec (`doc/specs/<name>.md`) with the owner before any code. Report the script's one line.
