"""Check that every label, citation, glossary key, diagram and image of the report resolves.

From the repository root:

    uv run scripts/check_references.py
    uv run scripts/check_references.py --lang fr      # one edition only

In each edition:
    - a label is defined once and starts with a prefix of the authoring guide
      (part:, chap:, mis:, sec:, fig:, tab:, lst:)
    - every \\cref, \\Cref, \\ref and \\pageref names a label of the edition
    - every \\cite key is an entry of src/common/bibliography/*.bib, by its key or by one
      of its `ids`
    - every \\gls, \\glspl, \\Gls, \\Glspl and \\glslink key is a \\term or an \\acronym of
      the edition; a key is defined once; every entry is used, in the text or in the
      description of another entry
    - every diagram (\\input{common/figures/...}) and every image (\\includegraphics,
      \\screenshot; the extension may be left out) exists

In the files shared by the editions:
    - a bibliography key or alias is defined once, and every entry is cited by at least
      one of the checked editions
    - every diagram of src/common/figures/ is read by a content file, and every image
      under src/common/img/ is used by a content file, a diagram or the logos of
      common/metadata.tex

Exit status: 1 when a check fails, 0 otherwise; 2 when the sources are not found.
"""

import argparse
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

from texsource import (
    BibEntry,
    Finding,
    GlossaryEntry,
    Occurrence,
    SourceError,
    add_source_arguments,
    bibliography_files,
    citations,
    content_files,
    display_path,
    editions,
    figure_files,
    glossary_entries,
    glossary_files,
    glossary_uses,
    graphics,
    image_files,
    is_figure,
    labels,
    located,
    logos,
    metadata_file,
    plural,
    read_all,
    read_bib,
    references,
    report,
    resolve_figure,
    resolve_image,
)

LABEL_PREFIXES: tuple[str, ...] = (
    "part:",
    "chap:",
    "mis:",
    "sec:",
    "fig:",
    "tab:",
    "lst:",
)


@dataclass(frozen=True)
class Edition:
    """The code of the files of one edition, by path."""

    language: str
    content: dict[Path, str]
    glossary: dict[Path, str]

    @property
    def texts(self) -> dict[Path, str]:
        """Everything that is printed: the content files, then the glossary."""
        return {**self.content, **self.glossary}


def read_edition(root: Path, language: str) -> Edition:
    return Edition(
        language=language,
        content=read_all(content_files(root, language)),
        glossary=read_all(glossary_files(root, language)),
    )


# ---------- Labels and cross-references ----------


def check_labels(edition: Edition, root: Path) -> list[Finding]:
    """Labels defined twice or badly named, and references to a label that does not exist."""
    findings: list[Finding] = []
    defined: dict[str, tuple[Path, int]] = {}
    for path, label in located(edition.content, labels):
        if label.value in defined:
            first, line = defined[label.value]
            where: str = f"{display_path(first, root)}:{line}"
            message: str = f"label '{label.value}' is already defined in {where}"
            findings.append(Finding(path, label.line, message))
        defined.setdefault(label.value, (path, label.line))
        if not label.value.startswith(LABEL_PREFIXES):
            message = f"label '{label.value}' has none of the prefixes {', '.join(LABEL_PREFIXES)}"
            findings.append(Finding(path, label.line, message))
    findings += [
        Finding(path, target.line, f"reference to '{target.value}': no such label")
        for path, target in located(edition.texts, references)
        if target.value not in defined
    ]
    return findings


# ---------- Bibliography ----------


def read_bibliography(root: Path) -> list[tuple[Path, BibEntry]]:
    """Every entry of the bibliography files, with the file it comes from."""
    return [
        (path, entry) for path in bibliography_files(root) for entry in read_bib(path)
    ]


def check_bibliography_keys(
    bibliography: list[tuple[Path, BibEntry]], root: Path
) -> list[Finding]:
    """Keys and aliases that two entries share."""
    findings: list[Finding] = []
    defined: dict[str, tuple[Path, int]] = {}
    for path, entry in bibliography:
        for name in entry.names:
            if name in defined:
                first, line = defined[name]
                where: str = f"{display_path(first, root)}:{line}"
                message: str = (
                    f"bibliography key '{name}' is already defined in {where}"
                )
                findings.append(Finding(path, entry.line, message))
            defined.setdefault(name, (path, entry.line))
    return findings


def check_citations(edition: Edition, known: set[str]) -> list[Finding]:
    """Citations of a key that no bibliography entry has."""
    return [
        Finding(
            path, key.line, f"citation of '{key.value}': no such bibliography entry"
        )
        for path, key in located(edition.texts, citations)
        if key.value not in known
    ]


def uncited_entries(
    bibliography: list[tuple[Path, BibEntry]], cited: set[str]
) -> list[Finding]:
    """Entries that no checked edition cites, by their key or by an alias."""
    return [
        Finding(path, entry.line, f"bibliography entry '{entry.key}' is never cited")
        for path, entry in bibliography
        if cited.isdisjoint(entry.names)
    ]


# ---------- Glossary ----------


def check_glossary(edition: Edition, root: Path) -> list[Finding]:
    """Keys defined twice, keys used and not defined, entries that nothing uses."""
    entries: list[tuple[Path, GlossaryEntry]] = [
        (path, entry)
        for path, text in edition.glossary.items()
        for entry in glossary_entries(text)
    ]
    findings: list[Finding] = []
    defined: dict[str, tuple[Path, int]] = {}
    for path, entry in entries:
        if entry.key in defined:
            first, line = defined[entry.key]
            where: str = f"{display_path(first, root)}:{line}"
            message: str = f"glossary key '{entry.key}' is already defined in {where}"
            findings.append(Finding(path, entry.line, message))
        defined.setdefault(entry.key, (path, entry.line))

    findings += [
        Finding(
            path,
            use.line,
            f"glossary key '{use.value}' is not a \\term or an \\acronym",
        )
        for path, use in located(edition.texts, glossary_uses)
        if use.value not in defined
    ]

    used: set[str] = {use.value for _, use in located(edition.content, glossary_uses)}
    for _, entry in entries:
        # an entry does not count as used because its own description names it
        used |= {
            use.value for use in glossary_uses(entry.text) if use.value != entry.key
        }
    findings += [
        Finding(path, entry.line, f"{entry.kind} '{entry.key}' is never used")
        for path, entry in entries
        if entry.key not in used
    ]
    return findings


# ---------- Diagrams and images ----------

Extract = Callable[[str], list[Occurrence]]


def resolve_graphic(root: Path, target: str) -> Path | None:
    """File of a diagram or of an image named in a source, or None when it does not exist."""
    if is_figure(target):
        path: Path = resolve_figure(root, target)
        return path if path.is_file() else None
    return resolve_image(root, target)


def missing_graphics(
    root: Path, texts: Mapping[Path, str], extract: Extract
) -> list[Finding]:
    """Diagrams and images that ``texts`` include and that do not exist."""
    return [
        Finding(path, item.line, f"'{item.value}' does not exist")
        for path, item in located(texts, extract)
        if resolve_graphic(root, item.value) is None
    ]


def used_graphics(root: Path, texts: Mapping[Path, str], extract: Extract) -> set[Path]:
    """Files of the diagrams and images that ``texts`` include."""
    resolved: Iterator[Path | None] = (
        resolve_graphic(root, item.value) for _, item in located(texts, extract)
    )
    return {path for path in resolved if path is not None}


def unused_graphics(root: Path, used: set[Path]) -> list[Finding]:
    """Diagrams and images of common/ that nothing includes."""
    findings: list[Finding] = [
        Finding(path, 0, "diagram that no content file reads with \\input")
        for path in figure_files(root)
        if path not in used
    ]
    findings += [
        Finding(path, 0, "image that no content file, diagram or logo uses")
        for path in image_files(root)
        if path not in used
    ]
    return findings


# ---------- The whole check ----------


def check(root: Path, languages: list[str]) -> list[Finding]:
    """Every finding of the script for the given editions."""
    bibliography: list[tuple[Path, BibEntry]] = read_bibliography(root)
    known: set[str] = {name for _, entry in bibliography for name in entry.names}
    # what both editions share: the diagrams, and the logos named in the metadata
    diagrams: dict[Path, str] = read_all(figure_files(root))
    metadata: dict[Path, str] = read_all(
        path for path in [metadata_file(root)] if path.is_file()
    )

    findings: list[Finding] = check_bibliography_keys(bibliography, root)
    findings += missing_graphics(root, diagrams, graphics)
    findings += missing_graphics(root, metadata, logos)
    used: set[Path] = used_graphics(root, diagrams, graphics) | used_graphics(
        root, metadata, logos
    )
    cited: set[str] = set()
    for language in languages:
        edition: Edition = read_edition(root, language)
        findings += check_labels(edition, root)
        findings += check_citations(edition, known)
        findings += check_glossary(edition, root)
        findings += missing_graphics(root, edition.content, graphics)
        used |= used_graphics(root, edition.content, graphics)
        cited |= {key.value for _, key in located(edition.texts, citations)}
    findings += uncited_entries(bibliography, cited)
    findings += unused_graphics(root, used)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check the labels, citations, glossary keys, diagrams and images."
    )
    add_source_arguments(parser)
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        languages: list[str] = editions(args.root, args.lang)
    except SourceError as error:
        parser.error(str(error))

    files: int = sum(len(content_files(args.root, language)) for language in languages)
    ok: str = (
        f"references of {' and '.join(languages)} ({plural(files, 'content file')})"
    )
    return report(check(args.root, languages), args.root, ok)


if __name__ == "__main__":
    raise SystemExit(main())
