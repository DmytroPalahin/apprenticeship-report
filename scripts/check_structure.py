"""Check that each edition of the report has its files, and that both have the same skeleton.

From the repository root:

    uv run scripts/check_structure.py
    uv run scripts/check_structure.py --lang fr      # while the English edition is not written

Files of each edition:
    - every \\reportfile{<path>} of src/main.tex exists as src/<lang>/<path>.tex, once
    - the files that main.tex reads itself exist: metadata.tex, glossary/terms.tex and
      glossary/acronyms.tex
    - no other .tex file lies under src/<lang>/

Parity, when two editions are checked: a file and its translation have
    - the same sequence of headings (\\reportpart, \\chapter, \\addchap, \\mission,
      \\section, \\subsection, \\subsubsection; their kind, not their title)
    - the same sequence of labels
    - the same sequence of diagrams and images
    - the same sequence of listings (language and label)
    - the same set of citation keys
  and both glossaries define the same terms and the same acronyms.

For each file, only the first difference of each kind is reported, with its line in both
editions.

Exit status: 1 when a check fails, 0 otherwise; 2 when the sources are not found.
"""

import argparse
from collections.abc import Callable
from pathlib import Path

from texsource import (
    EDITION_FILES,
    Finding,
    Occurrence,
    SourceError,
    add_source_arguments,
    citations,
    content_file,
    display_path,
    editions,
    find_environments,
    glossary_entries,
    glossary_files,
    graphics,
    labels,
    plural,
    read_tex,
    report,
    report_paths,
    source_directory,
    structure,
)

# ---------- Files of an edition ----------


def check_files(root: Path, language: str) -> list[Finding]:
    """Listed files that are missing or listed twice, and files that nothing reads."""
    main: Path = source_directory(root) / "main.tex"
    folder: Path = source_directory(root) / language
    findings: list[Finding] = []
    listed: set[Path] = set()
    for item in report_paths(root):
        path: Path = content_file(root, language, item.value)
        if path in listed:
            findings.append(Finding(main, item.line, f"{item.value} is listed twice"))
        elif not path.is_file():
            missing: str = f"{display_path(path, root)} does not exist"
            findings.append(Finding(main, item.line, missing))
        listed.add(path)

    expected: set[Path] = {folder / name for name in EDITION_FILES}
    findings += [
        Finding(main, 0, f"{display_path(path, root)} does not exist")
        for path in sorted(expected)
        if not path.is_file()
    ]
    known: set[Path] = listed | expected
    findings += [
        Finding(
            path, 0, "not listed in main.tex: add a \\reportfile or delete the file"
        )
        for path in sorted(folder.rglob("*.tex"))
        if path not in known
    ]
    return findings


# ---------- Parity of two editions ----------


def headings(text: str) -> list[Occurrence]:
    """Kind of each heading of ``text``, in order: "\\chapter", "\\section*"..."""
    return [
        Occurrence(f"\\{command.name}{'*' if command.starred else ''}", command.line)
        for command in structure(text)
    ]


def listings(text: str) -> list[Occurrence]:
    """Language and label of each listing of ``text``, in order."""
    return [
        Occurrence(
            f"{block.arguments[0].strip()} {block.arguments[2].strip()}", block.line
        )
        for block in find_environments(text, "codeblock", 3)
    ]


# what is compared in order, and the function that reads it from a text
SEQUENCES: tuple[tuple[str, Callable[[str], list[Occurrence]]], ...] = (
    ("heading", headings),
    ("label", labels),
    ("figure", graphics),
    ("listing", listings),
)


def first_difference(first: list[Occurrence], second: list[Occurrence]) -> int | None:
    """Index where two sequences stop being equal, or None when they are equal.

    When one sequence is the beginning of the other, the index is its length.
    """
    for index, (one, other) in enumerate(zip(first, second, strict=False)):
        if one.value != other.value:
            return index
    return None if len(first) == len(second) else min(len(first), len(second))


def compare_sequences(
    kind: str,
    first: Path,
    one: list[Occurrence],
    second: Path,
    other: list[Occurrence],
    root: Path,
) -> list[Finding]:
    """The first difference between a sequence of a file and that of its translation."""
    index: int | None = first_difference(one, other)
    if index is None:
        return []
    if index == len(other):
        there: str = display_path(second, root)
        message: str = f"{kind}: {one[index].value} has no counterpart in {there}"
        return [Finding(first, one[index].line, message)]
    if index == len(one):
        there = display_path(first, root)
        message = f"{kind}: {other[index].value} has no counterpart in {there}"
        return [Finding(second, other[index].line, message)]
    there = f"{display_path(second, root)}:{other[index].line}"
    message = f"{kind}: {one[index].value} here, {other[index].value} in {there}"
    return [Finding(first, one[index].line, message)]


def compare_citations(
    path: Path,
    cited: list[Occurrence],
    there: Path,
    cited_there: list[Occurrence],
    root: Path,
) -> list[Finding]:
    """Keys that a file cites and its translation does not, whatever their order."""
    known: set[str] = {item.value for item in cited_there}
    missing: list[Occurrence] = [item for item in cited if item.value not in known]
    if not missing:
        return []
    keys: str = ", ".join(dict.fromkeys(item.value for item in missing))
    message: str = f"citation: {keys} not cited in {display_path(there, root)}"
    return [Finding(path, missing[0].line, message)]


def compare_files(first: Path, second: Path, root: Path) -> list[Finding]:
    """Differences between the skeleton of a file and the skeleton of its translation."""
    one, other = read_tex(first), read_tex(second)
    findings: list[Finding] = []
    for kind, extract in SEQUENCES:
        findings += compare_sequences(
            kind, first, extract(one), second, extract(other), root
        )
    findings += compare_citations(first, citations(one), second, citations(other), root)
    findings += compare_citations(second, citations(other), first, citations(one), root)
    return findings


def compare_glossaries(root: Path, first: str, second: str) -> list[Finding]:
    """Terms and acronyms that one edition defines and the other does not."""
    defined: dict[str, dict[tuple[str, str], tuple[Path, int]]] = {}
    for language in (first, second):
        defined[language] = {
            (entry.kind, entry.key): (path, entry.line)
            for path in glossary_files(root, language)
            for entry in glossary_entries(read_tex(path))
        }
    findings: list[Finding] = []
    for language, other in ((first, second), (second, first)):
        for (kind, key), (path, line) in defined[language].items():
            if (kind, key) not in defined[other]:
                message: str = f"{kind} '{key}' is not defined in the {other} glossary"
                findings.append(Finding(path, line, message))
    return findings


def has_glossary(root: Path, language: str) -> bool:
    folder: Path = source_directory(root) / language / "glossary"
    return (folder / "terms.tex").is_file() and (folder / "acronyms.tex").is_file()


def check_parity(root: Path, first: str, second: str) -> list[Finding]:
    """Compare every file that exists in both editions, then the two glossaries."""
    findings: list[Finding] = []
    for path in dict.fromkeys(item.value for item in report_paths(root)):
        one, other = content_file(root, first, path), content_file(root, second, path)
        if one.is_file() and other.is_file():
            findings += compare_files(one, other, root)
    # a glossary file that is missing is reported by check_files, not entry by entry here
    if has_glossary(root, first) and has_glossary(root, second):
        findings += compare_glossaries(root, first, second)
    return findings


def check(root: Path, languages: list[str]) -> list[Finding]:
    """Every finding of the script for the given editions."""
    findings: list[Finding] = []
    for language in languages:
        findings += check_files(root, language)
    for other in languages[1:]:
        findings += check_parity(root, languages[0], other)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check the files of each edition and the parity of the two editions."
    )
    add_source_arguments(parser)
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        languages: list[str] = editions(args.root, args.lang)
    except SourceError as error:
        parser.error(str(error))

    listed: str = plural(len(report_paths(args.root)), "content file")
    parity: str = ", same skeleton" if len(languages) > 1 else ""
    ok: str = f"structure of {' and '.join(languages)} ({listed}{parity})"
    return report(check(args.root, languages), args.root, ok)


if __name__ == "__main__":
    raise SystemExit(main())
