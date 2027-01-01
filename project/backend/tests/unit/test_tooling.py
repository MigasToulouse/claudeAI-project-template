"""The checking tools: the git hook installs Ruff on its own, so its version range must be the project's."""
import importlib.util
import re


def test_the_git_hook_uses_the_ruff_range_of_pyproject(project_root):
    """.pre-commit-config.yaml and the lint group of pyproject.toml: the same Ruff range."""
    def ranges(name: str) -> list[str]:
        return re.findall(r'"(ruff[<>=!~][^"]*)"', (project_root / name).read_text(encoding="utf-8"))

    assert ranges(".pre-commit-config.yaml") == ranges("pyproject.toml") != []


def test_the_lint_hook_checks_every_folder_ruff_includes(project_root):
    """A Python file in each folder of Ruff's include (pyproject.toml): lint_after_edit.py checks it after an edit."""
    hook = project_root / ".claude" / "hooks" / "lint_after_edit.py"
    spec = importlib.util.spec_from_file_location("lint_after_edit", hook)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    toml = (project_root / "pyproject.toml").read_text(encoding="utf-8")
    include = re.findall(r'"([^"]+)"', re.search(r"^include = \[(.*)\]", toml, re.M).group(1))
    samples = [pattern.replace("**/", "x/").replace("*", "x") for pattern in include]
    assert samples and all(module.CHECKED.match(sample) for sample in samples)
