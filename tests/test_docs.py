"""Links of the Markdown files of the repository.

A relative link must open a file of the repository, and a link to a heading must find it.
A link to this repository on GitHub (`.../blob/main/<path>`, a file of the latest release)
must name a file that exists: a renamed edition breaks no download button unnoticed.

People are named in the acknowledgements only. Each README repeats those of the report in its
language: the people it thanks must be the people the report thanks.
"""

from pathlib import Path
import re
from typing import TYPE_CHECKING
import unicodedata
from urllib.parse import SplitResult, unquote, urlsplit

import pytest

from check_style import ACKNOWLEDGEMENTS, PERSON, squeeze
from texsource import read_tex, source_directory

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT: Path = Path(__file__).resolve().parent.parent
DOCS: list[str] = [
    "README.md",
    "README.fr.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "docs/architecture.md",
    "docs/authoring-guide.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
]
REPOSITORY: str = "/DmytroPalahin/apprenticeship-report/"
CODE_BLOCK: re.Pattern[str] = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)
HEADING: re.Pattern[str] = re.compile(r"^#{1,6} +(.+?) *$", re.MULTILINE)
LINK: re.Pattern[str] = re.compile(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"")


def prose(path: Path) -> str:
    """Text of a Markdown file without its code blocks, where # starts a comment."""
    return CODE_BLOCK.sub("", path.read_text(encoding="utf-8"))


def anchor(heading: str) -> str:
    """Anchor GitHub gives a heading: lower case, spaces as hyphens; only letters, marks,
    digits, "_" and "-" are kept, so an emoji is dropped but its variation selector stays."""
    kept: Iterator[str] = (
        char
        for char in heading.lower()
        if char in " -" or unicodedata.category(char)[0] in "LMN" or char == "_"
    )
    return "".join(kept).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    """Anchors of the headings of a Markdown file; a repeated heading gets -1, -2..."""
    found: set[str] = set()
    for heading in HEADING.findall(prose(path)):
        base: str = anchor(heading)
        name: str = base
        number: int = 0
        while name in found:
            number += 1
            name = f"{base}-{number}"
        found.add(name)
    return found


def links(path: Path) -> list[str]:
    """Targets of the Markdown links, images and HTML links of a file."""
    return [markdown or html for markdown, html in LINK.findall(prose(path))]


def target(link: str, source: Path) -> tuple[Path, str] | None:
    """File of the repository a link points to, and its anchor; None for another site."""
    parts: SplitResult = urlsplit(link)
    if parts.scheme in {"http", "https"}:
        path: str = unquote(parts.path)
        if parts.netloc != "github.com" or not path.startswith(REPOSITORY):
            return None
        path = path.removeprefix(REPOSITORY)
        for prefix in ("raw/main/", "blob/main/", "tree/main/"):
            if path.startswith(prefix):
                return ROOT / path.removeprefix(prefix), parts.fragment
        if path.startswith("actions/workflows/"):
            return ROOT / ".github" / "workflows" / Path(path).name, ""
        if path.startswith("releases/latest/download/"):
            # the release holds one PDF per edition, named after its root file in src/
            return ROOT / "src" / Path(path).with_suffix(".tex").name, ""
        return None
    if parts.scheme:  # mailto:, tel:
        return None
    file: Path = source.parent / unquote(parts.path) if parts.path else source
    return file, unquote(parts.fragment)


def test_anchor_as_github_writes_it() -> None:
    assert anchor("⚙️ Build locally") == "️-build-locally"
    assert anchor("\U0001f680 CI/CD") == "-cicd"
    assert anchor("The pre-commit hooks (`make hooks`)") == (
        "the-pre-commit-hooks-make-hooks"
    )


@pytest.mark.parametrize("doc", DOCS)
def test_links_to_the_repository_open(doc: str) -> None:
    broken: list[str] = []
    for link in links(ROOT / doc):
        found: tuple[Path, str] | None = target(link, ROOT / doc)
        if found is None:
            continue
        file, fragment = found
        if not file.exists():
            broken.append(f"{link}: {file.relative_to(ROOT)} does not exist")
        elif fragment and file.suffix == ".md" and fragment not in anchors(file):
            broken.append(f"{link}: no heading of {file.name} has this anchor")
    assert not broken, "\n".join(broken)


def test_each_readme_links_to_the_other_language() -> None:
    assert "README.fr.md" in links(ROOT / "README.md")
    assert "README.md" in links(ROOT / "README.fr.md")


def test_both_readmes_offer_the_same_editions_and_previews() -> None:
    """Same PDFs to download and same page previews in English and in French."""

    def offered(doc: str) -> set[Path]:
        files: set[Path] = {
            found[0]
            for link in links(ROOT / doc)
            if (found := target(link, ROOT / doc))
        }
        return {file for file in files if file.suffix in {".tex", ".png"}}

    assert offered("README.md"), "README.md offers no edition and no preview"
    assert offered("README.fr.md") == offered("README.md")


@pytest.mark.parametrize(
    ("readme", "language"), [("README.md", "en"), ("README.fr.md", "fr")]
)
def test_a_readme_thanks_the_people_the_report_thanks(
    readme: str, language: str
) -> None:
    """Nobody is named in a README who is not thanked in the report, and nobody the report
    thanks is forgotten."""

    def thanked(text: str) -> set[str]:
        return {squeeze(found.group(1)) for found in PERSON.finditer(text)}

    report: Path = source_directory(ROOT) / language / ACKNOWLEDGEMENTS
    page: set[str] = thanked(prose(ROOT / readme))
    assert page, f"{readme} thanks nobody"
    assert page == thanked(read_tex(report))
