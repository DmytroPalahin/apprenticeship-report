"""The workflows of .github/workflows/ keep a promise that no run of CI checks.

An action called by tag runs whatever commit the tag points to that day: every action
is pinned to a commit, with its version in a comment for the reader and for Dependabot.
"""

from pathlib import Path
import re

ROOT: Path = Path(__file__).resolve().parent.parent
WORKFLOWS: list[Path] = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
USES: re.Pattern[str] = re.compile(
    r"\s*(?:- )?uses: (?P<action>\S+)@(?P<ref>\S+?)(?: # (?P<version>\S+))?"
)
# a workflow of this repository called by another one: it has no version to pin
LOCAL: re.Pattern[str] = re.compile(r"\s*(?:- )?uses: \./\S+")


def actions_of(workflow: Path) -> list[re.Match[str]]:
    """Each `uses:` line of a workflow: the action, what it is pinned to, its comment."""
    lines: list[str] = workflow.read_text(encoding="utf-8").splitlines()
    called: list[str] = [
        line
        for line in lines
        if re.match(r"\s*(- )?uses:", line) and not LOCAL.fullmatch(line)
    ]
    found: list[re.Match[str]] = [
        match for line in called if (match := USES.fullmatch(line))
    ]
    assert len(found) == len(called), f"{workflow.name}: a `uses:` line was not read"
    return found


def test_every_action_is_pinned_to_a_commit() -> None:
    assert WORKFLOWS, "no workflow found in .github/workflows/"
    for workflow in WORKFLOWS:
        for used in actions_of(workflow):
            where: str = f"{workflow.name}: {used['action']}"
            assert re.fullmatch(r"[0-9a-f]{40}", used["ref"]), (
                f"{where} is pinned to '{used['ref']}', not to a commit hash"
            )
            assert re.fullmatch(r"v?\d+(\.\d+)*", used["version"] or ""), (
                f"{where} has no version in a comment after its hash"
            )
