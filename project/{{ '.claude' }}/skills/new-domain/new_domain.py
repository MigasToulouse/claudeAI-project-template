"""Makes a new domain of the back end, always with the same shape (ADR-1):

    uv run python .claude/skills/new-domain/new_domain.py <name> "<what it does, in one line>"

backend/src/<package>/domains/<name>/ with its CLAUDE.md and its five layers (empty, with docstrings), a page in
doc/domains/, a spec to fill in doc/specs/, and an import-linter contract for its layers in pyproject.toml.
Nothing is changed if the name is wrong or the domain exists.
"""
from __future__ import annotations

import keyword
import os
import re
import shutil
import sys
import textwrap

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
NAME = re.compile(r"^[a-z][a-z0-9_]*$")
NAME_LONGEST = 30               # so the layers' docstrings, which hold it, stay within the 120 characters of a line
WIDTH = 116                     # the description's lines in __init__.py, within 120 with the quotes
# From the top layer to the bottom: each may import only those below it
LAYERS = {
    "routes": "The HTTP endpoints of {name}: thin, they validate with schemas and call service.",
    "schemas": "What the API takes and gives for {name}, validated at the edge.",
    "service": "The use cases of {name}: what it does, with the models and the repository.",
    "repository": "Reads and writes of {name} in the database (through platform.db).",
    "models": "The data and rules of {name}: no files, network or database here.",
}
CLAUDE_MD = """# Domain {name}

{what}.

- Layers, from the top: routes <- schemas <- service <- repository <- models (import-linter checks it).
- Other domains use this one only through `__init__.py`: what it exports there is its public API.
- Its spec: `doc/specs/{name}.md`; its page: `doc/domains/{name}.md`.
- [[Rules of this domain: its data, its invariants, its ADRs.]]
"""
CONTRACT = """
[[tool.importlinter.contracts]]
name = "Layers of the domain {name}"
type = "layers"
containers = ["{package}.domains.{name}"]
layers = [{layers}]
"""


def package() -> str:
    with open(os.path.join(PROJECT, "pyproject.toml"), encoding="utf-8") as f:
        found = re.search(r'^root_package = "(\w+)"', f.read(), re.M)
    if not found:
        sys.exit("pyproject.toml has no root_package for import-linter")
    return found.group(1)


def write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main(args: list[str]) -> int:
    if (len(args) != 2 or not NAME.match(args[0]) or len(args[0]) > NAME_LONGEST or keyword.iskeyword(args[0])
            or not args[1].strip() or any(c in args[1] for c in '"\\')):
        print(f'Use: new_domain.py <name: lower case, digits, _, at most {NAME_LONGEST}, not a Python keyword> '
              '"<what it does, in one line, without double quotes or backslashes>"')
        return 2
    name, what = args[0], args[1].strip().rstrip(".")
    root = package()
    folder = os.path.join(PROJECT, "backend", "src", root, "domains", name)
    toml = os.path.join(PROJECT, "pyproject.toml")
    with open(toml, encoding="utf-8") as f:
        contract_there = f'name = "Layers of the domain {name}"' in f.read()
    if os.path.exists(folder) or contract_there:
        print(f"The domain {name} exists already (its folder or its contract): nothing changed.")
        return 1
    what_lines = "\n".join(textwrap.wrap(f"{what}.", WIDTH))
    write(os.path.join(folder, "__init__.py"), f'"""{what_lines}\n\nThe public API of the domain: only what is '
                                               'imported here may be used by other domains.\n"""\n')
    for layer, docstring in LAYERS.items():
        write(os.path.join(folder, f"{layer}.py"), f'"""{docstring.format(name=name)}"""\n')
    write(os.path.join(folder, "CLAUDE.md"), CLAUDE_MD.format(name=name, what=what))
    page = os.path.join(PROJECT, "doc", "domains", f"{name}.md")
    if not os.path.exists(page):                                # never over a page the owner wrote
        write(page, f"# {name}\n\n{what}.\n\n[[What users can do with it, its data, and how it talks to other "
                    f"domains.]]\n")
    spec = os.path.join(PROJECT, "doc", "specs", f"{name}.md")
    if not os.path.exists(spec):
        shutil.copyfile(os.path.join(PROJECT, "doc", "specs", "template.md"), spec)
    layers = ", ".join(f'"{layer}"' for layer in LAYERS)
    with open(toml, "a", encoding="utf-8", newline="\n") as f:
        f.write(CONTRACT.format(name=name, package=root, layers=layers))
    print(f"Domain {name}: backend/src/{root}/domains/{name}/ (CLAUDE.md and {len(LAYERS)} layers), "
          f"doc/domains/{name}.md, doc/specs/{name}.md to fill, and its layers contract in pyproject.toml.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
