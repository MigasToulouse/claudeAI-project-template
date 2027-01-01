# Templates

Generic starting points for a software project worked on with AI agents, as a [Copier](https://copier.readthedocs.io)
template. Nothing in them is specific to any project.

## Make a new project

```bash
uvx copier copy gh:MigasToulouse/claudeAI-project-template ../new_project                  # the latest version tag
uvx copier copy --vcs-ref main gh:MigasToulouse/claudeAI-project-template ../new_project   # the newest commit
```

`uvx` runs Copier without installing it anywhere. The repository is private: git on that computer has to be signed in to
GitHub. It asks the questions of `copier.yml` (Enter takes the
default) and writes the files. Placeholders:

- `{{ name }}`: filled by Copier from the answers.
- `[[...]]`: left for you to write by hand (a decision's context, a rule of the project, a term of the glossary).

| Question | Default | Used for |
|---|---|---|
| `project` | | The name, everywhere |
| `one_line` | | What it is ("`project` is ..."), in `CLAUDE.md` and the agents |
| `docs_folder` | `doc` | Where the design documents go |
| `tests_folder` | `tests` | The tests `check` runs |
| `run_command` | `uv run python -m <project>` | `CLAUDE.md` |
| `test_command` | `uv run --group test python -m pytest` | `CLAUDE.md` and `check` |
| `lint_commands` | Ruff and Vulture with `uv run --group lint` | `CLAUDE.md` and `check` (separated by commas) |
| `config_file` | `config.json` | The single file of settings |
| `website` | yes | Adds the `docs-writer` agent and the website build |
| `protected_paths` | (none) | Folders Claude may only change with your approval (comma-separated text in their paths): adds the `protect.py` hook |
| `docs_build` | `uv run --group docs mkdocs build --strict` | Only with a website |

## What it makes

| File | What it is |
|---|---|
| `CLAUDE.md` | Instructions loaded in every turn: keep it short (about 8,000 characters), rules and pointers only |
| `<docs>/ADR.md` | Architecture Decision Records in the MADR format, with ADR-2, the guardrails, mapped to the OWASP Agentic risks |
| `<docs>/ToDo.md` | Planned work: features, changes, setup |
| `<docs>/specs/template.md` | The spec of a feature before it's built: copy it once per feature |
| `<docs>/code-guide.md` | The detail of the code, module by module, that `CLAUDE.md` points to |
| `<docs>/glossary.md` | The words of the domain and of the program (arc42, section 12) |
| `<docs>/quality-and-risks.md` | Quality goals in order, risks and technical debt (arc42, sections 10 and 11) |
| `.claude/agents/` | `tester`, `code-reviewer` and, with a website, `docs-writer`, each with its model, effort and local memory |
| `.claude/skills/check/` | Tests in parallel parts, then the linters, in one short summary |
| `.claude/skills/precommit/` | Personal data, user folders, secret files and root images in the changes, before a commit |
| `.pre-commit-config.yaml` | The checks git runs before every commit: gitleaks, the precommit script, the linters |
| `.claude/settings.json` | Shared permissions (allow read-only, ask for commits, pushes and deletions, deny secrets) and the hooks |
| `.claude/hooks/` | `protect.py` (with `protected_paths`) and `lint_after_edit.py` (with Ruff among the linters) |
| `.copier-answers.yml` | The answers, for `copier update` |

`extras/new-skill/` isn't copied: it's the skeleton of a skill (`SKILL.md` and a script) to copy by hand into
`.claude/skills/<name>/` whenever a procedure repeats.

## Updates

`copier update`, run in a project made from the template, brings in later changes of the template. It needs the
template's version tags (`v0.1.0`, `v0.2.0`...): tag every change meant for the projects. It shows the differences
and asks where a project changed the same lines.

## The rules they carry

- **Decisions:** an accepted ADR is never rewritten; a change is a new ADR that replaces it.
- **Specs:** a feature that changes behaviour starts with a spec the owner approves before any code.
- **Procedures are scripts:** anything done the same way twice becomes a skill whose script prints a short summary,
  so agents don't spend tokens retyping commands and reading logs.
- **Models by kind of work:** the strongest model only where mistakes cost most (review, architecture, security).
- **Privacy:** no personal data or user folders in what's committed; agent memory stays local.
- **The owner decides:** full checks, commits and pushes only with the owner's yes.

## Changing the templates

Keep them free of anything of a single project. When a document, agent or skill of a project made from them gets a
better structure, bring the template in step, then try it: `uvx copier copy --defaults --data project=demo --data
"one_line=a demo" . <scratch folder>`, and lint the scripts it made (`check.py.jinja` can only be linted that way).
Then commit and tag a new version.

The folder `{{ '.claude' }}` has that name on purpose: as `.claude`, Claude Code would load its agents and skills
when working in this repository, or in a project that includes it. Copier writes it as `.claude`.
