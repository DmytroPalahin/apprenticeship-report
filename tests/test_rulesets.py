"""The rulesets of .github/rulesets/ and the workflow they rely on agree.

GitHub holds a copy of each ruleset; these files are the reference. A required check
that no job reports any more would leave every pull request waiting for ever.
"""

import json
from pathlib import Path
import re
from typing import Any

ROOT: Path = Path(__file__).resolve().parent.parent
RULESETS: Path = ROOT / ".github" / "rulesets"
WORKFLOW: Path = ROOT / ".github" / "workflows" / "ci.yml"


def rules_of(name: str) -> dict[str, dict[str, Any]]:
    """Parameters of each rule of a ruleset, by rule type."""
    ruleset: dict[str, Any] = json.loads((RULESETS / name).read_text(encoding="utf-8"))
    return {rule["type"]: rule.get("parameters", {}) for rule in ruleset["rules"]}


def pull_request_trigger() -> str:
    """The lines of the `pull_request:` trigger of the workflow."""
    found: re.Match[str] | None = re.search(
        r"^  pull_request:.*\n((?:    .*\n)*)",
        WORKFLOW.read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
    assert found, "ci.yml has no pull_request trigger"
    return found.group(0)


def test_required_checks_are_jobs_of_the_workflow() -> None:
    rule: dict[str, Any] = rules_of("main.json")["required_status_checks"]
    checks: list[dict[str, Any]] = rule["required_status_checks"]
    required: set[str] = {check["context"] for check in checks}
    jobs: set[str] = set(
        re.findall(
            r'^    name: "([^"]+)"',
            WORKFLOW.read_text(encoding="utf-8"),
            flags=re.MULTILINE,
        )
    )
    assert required, "main.json requires no check"
    assert required <= jobs, f"no job of ci.yml is named {sorted(required - jobs)}"


def test_the_workflow_runs_on_every_pull_request() -> None:
    trigger: str = pull_request_trigger()
    assert "branches: [main]" in trigger
    assert "paths" not in trigger, "a path filter leaves the required check waiting"


def test_main_changes_through_signed_pull_requests_only() -> None:
    rules: dict[str, dict[str, Any]] = rules_of("main.json")
    assert {"pull_request", "required_signatures"} <= set(rules)
    assert {"deletion", "non_fast_forward"} <= set(rules)
    assert "rebase" not in rules["pull_request"]["allowed_merge_methods"]


def test_release_tags_are_never_moved_or_deleted() -> None:
    ruleset: dict[str, Any] = json.loads(
        (RULESETS / "release-tags.json").read_text(encoding="utf-8")
    )
    assert ruleset["target"] == "tag"
    assert ruleset["conditions"]["ref_name"]["include"] == ["refs/tags/v*"]
    assert {"deletion", "update"} <= set(rules_of("release-tags.json"))
    assert ruleset["bypass_actors"] == []
