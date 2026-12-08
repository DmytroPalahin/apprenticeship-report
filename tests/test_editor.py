"""The editor files of .vscode/ and the Makefile they call agree.

The tasks and the LaTeX Workshop recipes only run `make`: a target, a folder or an edition
they name must exist, so that a renamed target leaves no button that fails. The files are
plain JSON, without the comments VS Code tolerates: the check-json hook reads them too.
"""

import json
from pathlib import Path
import re
from typing import Any

import pytest

ROOT: Path = Path(__file__).resolve().parent.parent
VSCODE: Path = ROOT / ".vscode"
MAKEFILE: str = (ROOT / "Makefile").read_text(encoding="utf-8")
WORKSPACE: str = "%WORKSPACE_FOLDER%"
PREFIX: str = "latex-workshop.latex."


def editor_file(name: str) -> dict[str, Any]:
    """Content of a file of .vscode/."""
    content: dict[str, Any] = json.loads((VSCODE / name).read_text(encoding="utf-8"))
    return content


def makefile_value(variable: str) -> str:
    """Default value of a variable of the Makefile."""
    found: re.Match[str] | None = re.search(
        rf"^{variable}\s*\??=\s*(.*)$", MAKEFILE, flags=re.MULTILINE
    )
    assert found, f"the Makefile does not define {variable}"
    return found.group(1).strip()


def targets() -> set[str]:
    """Targets of the Makefile, as its .PHONY line lists them."""
    found: re.Match[str] | None = re.search(
        r"^\.PHONY: (.+)$", MAKEFILE, flags=re.MULTILINE
    )
    assert found, "the Makefile has no .PHONY line"
    return set(found.group(1).split())


def goals(arguments: list[str]) -> list[str]:
    """What a `make` command line builds: its arguments but -C DIR and VARIABLE=value."""
    kept: list[str] = []
    skip: bool = False
    for argument in arguments:
        if skip or argument == "-C":
            skip = not skip
        elif "=" not in argument:
            kept.append(argument)
    return kept


def settings() -> dict[str, Any]:
    """The LaTeX Workshop settings, without their common prefix."""
    return {
        key.removeprefix(PREFIX): value
        for key, value in editor_file("settings.json").items()
        if key.startswith(PREFIX)
    }


def test_goals_of_a_make_command_line() -> None:
    assert goals(["-C", WORKSPACE, "fr"]) == ["fr"]
    assert goals(["draft", "FILE=${relativeFile}"]) == ["draft"]
    assert goals([]) == []


def test_tasks_run_targets_of_the_makefile() -> None:
    tasks: list[dict[str, Any]] = editor_file("tasks.json")["tasks"]
    assert tasks, "tasks.json defines no task"
    for task in tasks:
        assert task["command"] == "make", task["label"]
        built: list[str] = goals(task["args"])
        assert built, f"{task['label']}: no target"
        assert set(built) <= targets(), task["label"]


def test_one_task_is_the_default_build() -> None:
    tasks: list[dict[str, Any]] = editor_file("tasks.json")["tasks"]
    default: list[str] = [
        task["label"]
        for task in tasks
        if isinstance(task.get("group"), dict) and task["group"].get("isDefault")
    ]
    assert len(default) == 1, default


def test_recipes_run_targets_of_the_makefile_from_the_repository_root() -> None:
    tools: list[dict[str, Any]] = settings()["tools"]
    assert tools, "settings.json defines no tool"
    for tool in tools:
        assert tool["command"] == "make", tool["name"]
        # LaTeX Workshop starts a tool in the folder of the root file, src/
        assert tool["args"][:2] == ["-C", WORKSPACE], tool["name"]
        built: list[str] = goals(tool["args"])
        assert built, f"{tool['name']}: no target"
        assert set(built) <= targets(), tool["name"]


def test_recipes_use_defined_tools_and_the_default_recipe_exists() -> None:
    found: dict[str, Any] = settings()
    tools: set[str] = {tool["name"] for tool in found["tools"]}
    recipes: dict[str, list[str]] = {
        recipe["name"]: recipe["tools"] for recipe in found["recipes"]
    }
    for name, used in recipes.items():
        assert set(used) <= tools, name
    assert found["recipe.default"] in recipes


def test_viewer_reads_what_the_default_recipe_builds() -> None:
    """The PDF the viewer opens and the auxiliary files of the completion are those of
    the edition the default recipe builds, where the Makefile writes them."""
    found: dict[str, Any] = settings()
    recipes: dict[str, list[str]] = {
        recipe["name"]: recipe["tools"] for recipe in found["recipes"]
    }
    tools: dict[str, list[str]] = {
        tool["name"]: tool["args"] for tool in found["tools"]
    }
    (tool,) = recipes[found["recipe.default"]]
    (language,) = goals(tools[tool])
    edition: str = f"{makefile_value('EDITION')}-{language}"
    assert (ROOT / "src" / f"{edition}.tex").is_file()
    assert found["jobname"] == edition
    assert found["outDir"] == f"{WORKSPACE}/{makefile_value('DIST_DIR')}"
    assert found["auxDir"] == f"{makefile_value('BUILD_DIR')}/{language}"


def test_root_file_of_the_extension_exists() -> None:
    patterns: list[str] = settings()["search.rootFiles.include"]
    assert patterns
    for pattern in patterns:
        assert (ROOT / pattern).is_file(), pattern


def test_no_build_on_save() -> None:
    """A full edition takes minutes: the editor builds on request only."""
    assert settings()["autoBuild.run"] == "never"


@pytest.mark.parametrize("name", ["tasks.json", "settings.json", "extensions.json"])
def test_editor_files_are_tracked(name: str) -> None:
    """.gitignore ignores .vscode/ but these files."""
    ignore: str = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert f"\n!/.vscode/{name}\n" in ignore
