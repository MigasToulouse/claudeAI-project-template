# Project template

The starting point for a cloud web service, API-first, built with AI agents (Claude Code), as a
[Copier](https://copier.readthedocs.io) template. It makes the layout, the checking tools, the guardrails and the
rules; the stack (web framework, database, model SDK) is left for each project to choose (ADR-3 of the project).
Nothing in it is specific to any project.

## Make a new project

Needs [uv](https://docs.astral.sh/uv/getting-started/installation/) and git.

```bash
uvx copier copy --trust gh:MigasToulouse/claudeAI-project-template ../new_project                  # the latest version tag
uvx copier copy --trust --vcs-ref main gh:MigasToulouse/claudeAI-project-template ../new_project   # the newest commit
```

`uvx` runs Copier without installing it anywhere. The repository is private: git on that computer has to be signed in
to GitHub. It asks the questions of `copier.yml` (Enter takes the default), writes the files, then runs the setup
steps, which is what `--trust` allows:

1. `git init` (in a folder that's already a repository nothing changes; inside another repository's folder it
   makes a repository of its own);
2. `uv sync`: the back end and every checking tool into `.venv`, and `uv.lock`;
3. `uv run pre-commit install`: the checks git runs on every commit;
4. the `check` skill: the tests and the linters, which must all pass.

Without `--trust`, Copier refuses to run the steps; `--skip-tasks` writes the files only. If a step fails, Copier
deletes the new folder: make it again with `--skip-tasks`, then run the steps by hand to see why. Placeholders:

- `{{ name }}`: filled by Copier from the answers.
- `[[...]]`: left for you to write by hand (a decision's context, a rule of the project, a term of the glossary).

| Question | Default | Used for |
|---|---|---|
| `project` | | The name: folder, distribution and command (lower case, words joined by `-`) |
| `one_line` | | What it is ("`project` is ..."), in `CLAUDE.md`, the README and the agents: at most 100 characters, no `"` or `\` |
| `package` | `project` with `_` | The Python import name of the back end (not a Python keyword) |
| `python_min` | `3.12` | The oldest Python supported (3.11 or later) |
| `website` | yes | A MkDocs website from `doc/`, and the `docs-writer` agent |
| `protected_paths` | (none) | Folders Claude may only change with your approval (comma-separated text in their paths): adds the `protect.py` hook |

## What it makes

```
<project>/
├── CLAUDE.md                the rules for everything, short; each component and domain has its own
├── README.md  .gitignore  .pre-commit-config.yaml  .copier-answers.yml  [mkdocs.yml]
├── pyproject.toml           the uv workspace: components, checking tools and their settings, import rules
├── uv.lock
├── backend/                 the web service, API-first
│   ├── CLAUDE.md            layers, code and test rules
│   ├── pyproject.toml
│   ├── src/<package>/
│   │   ├── core/            settings (config.json and the environment), errors, JSON logs: standard library
│   │   ├── platform/        db, auth, ai, storage: added with the stack
│   │   ├── domains/         the business areas, made by the new-domain skill
│   │   ├── api/             the web app, added with the framework
│   │   ├── cli.py           admin jobs
│   │   └── config.json
│   └── tests/               unit/, integration/, errorhandling/, security/
├── doc/                     ADRs (layout, guardrails, stack), code guide, domains, specs, glossary,
│                            quality and risks, ToDo
└── .claude/
    ├── settings.json        permissions and hooks
    ├── agents/              tester, code-reviewer, docs-writer (with a website)
    ├── hooks/               rm_guard.py, lint_after_edit.py, protect.py (with protected_paths)
    └── skills/              check, precommit, new-domain
```

| Part | What it is |
|---|---|
| Layers | `core <- platform <- domains <- api, cli`, and inside a domain `models <- repository <- service <- schemas <- routes`: import-linter fails on an import the wrong way |
| Tools | Ruff (with the security rules), Vulture, import-linter, Pyright, pytest with coverage, pip-audit, pre-commit, MkDocs: dependency groups of the workspace |
| `check` | The four types of test in parallel, then Ruff, Vulture, the layers and Pyright, in one short summary |
| `precommit` | Personal data, user folders, secret files and root images in the changes |
| `new-domain` | A business area with its `CLAUDE.md`, its five layers, a doc page, a spec to fill and its import contract |
| Git hook | gitleaks, the precommit script and Ruff on every commit, with pre-commit's own Python (no uv needed) |
| `.claude/settings.json` | Allow read-only git and the linters; ask for commits, pushes, deletions and edits of the guardrails (`pyproject.toml` too); deny secrets and skipping the git hook; for both Bash and PowerShell |
| `rm_guard.py` | Asks before any `rm`, except of Claude's own temporary files (`%TEMP%/claude/`) |
| ADR-1 | The layout, and the planned shape: front end, ML with shared code, platform parts, infrastructure and CI, each added when a project needs it |
| ADR-2 | The guardrails, mapped to the OWASP Top 10 for Agentic Applications |
| ADR-4 | Security standards come before the ADRs; only the owner sets one aside |

`extras/new-skill/` isn't copied: it's the skeleton of a skill (`SKILL.md` and a script) to copy by hand into
`.claude/skills/<name>/` whenever a procedure repeats.

## Updates

`copier update --trust`, run in a project made from the template, brings in later changes of the template. It needs
the template's version tags (`v0.1.0`, `v0.2.0`...): tag every change meant for the projects. The project needs a
first commit and no uncommitted changes. It shows the differences and asks where a project changed the same lines.
The setup steps don't run on an update: then run `uv sync` and the `check` skill by hand.

## The rules it carries

- **Decisions:** an accepted ADR is never rewritten; a change is a new ADR that replaces it.
- **Specs:** a feature that changes behaviour starts with a spec the owner approves before any code.
- **Procedures are scripts:** anything done the same way twice becomes a skill whose script prints a short summary,
  so agents don't spend tokens retyping commands and reading logs.
- **Models by kind of work:** the strongest model only where mistakes cost most (review, architecture, security).
- **Privacy:** no personal data or user folders in what's committed; secrets only in the environment; agent memory
  stays local.
- **The owner decides:** full checks, commits and pushes only with the owner's yes.

## Changing the template

Keep it free of anything of a single project. When a document, agent or skill of a project made from it gets a
better structure, bring the template in step, then try it with each combination of answers (stage new files first:
Copier reads the repository):

```bash
uvx copier copy --trust --vcs-ref HEAD --defaults -d project=demo-app -d "one_line=a demo app" . <scratch folder>
uvx copier copy --trust --vcs-ref HEAD --defaults -d project=demo2 -d "one_line=a second demo" -d website=false -d "protected_paths=data/" . <another>
```

The setup steps end with `check`, which must pass. Then commit and tag a new version.

The folder `{{ '.claude' }}` has that name on purpose: as `.claude`, Claude Code would load its agents and skills
when working in this repository. Copier writes it as `.claude`.
