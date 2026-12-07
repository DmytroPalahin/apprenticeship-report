"""Check the writing and confidentiality rules of the authoring guide.

From the repository root:

    uv run scripts/check_style.py
    uv run scripts/check_style.py --lang fr      # one edition only

Writing rules, in each content file of an edition (the files listed in src/main.tex):
    - no manual layout: \\vspace, \\hspace, \\newpage, \\clearpage, \\pagebreak, \\bigskip,
      \\medskip, \\smallskip, \\noindent. Only front/abstract.tex may use \\medskip and
      \\noindent, for its line of keywords
    - no "\\\\" to end a line of text. A "\\\\" is accepted where it is not a paragraph
      break: in a table (tabular, tabularx, xltabular, longtable, tblr, array), in a
      tikzpicture, in a codeblock, and in the arguments of \\missioncard and of a heading
      (\\reportpart, \\chapter, \\addchap, \\mission, \\section, \\subsection,
      \\subsubsection). A minipage alone does not make it legal
    - no leftover: TODO, FIXME, XXX, "À rédiger", "lorem ipsum"; searched in the text and
      in the comments, not in the listings
    - French edition, as warnings only: "actuellement" and "en cours de", which betray a
      text that was not rewritten in the past

Confidentiality rules (the repository is public), in the content files, the glossary files
and the diagrams of src/common/figures/, comments and listings included:
    - no name of a person. The names are those of the acknowledgements ("Monsieur X Y",
      "Madame X Y", "Mr X Y", "Ms X Y", "Mrs X Y") and the \\reporttutor and \\reportmentor
      of common/metadata.tex; the author (\\reportauthor) is exempt. A family name of five
      letters or more is searched alone, a shorter one with the first name; upper and lower
      case are the same. The acknowledgements themselves may name people
    - no e-mail address, except at example.com, example.org and example.net
    - no http(s) URL whose host looks internal: it contains ".intra", ".local", ".corp" or
      "socgen", or it is an IPv4 address

A line that ends with the comment "% style: allow" is never reported.

Exit status: 1 when a rule is broken, 0 otherwise (a warning is not a failure); 2 when the
sources are not found.
"""

import argparse
from collections.abc import Iterable
from dataclasses import replace
from pathlib import Path
import re
from urllib.parse import urlsplit

from texsource import (
    STRUCTURE_COMMANDS,
    Command,
    Finding,
    SourceError,
    add_source_arguments,
    blank_verbatim,
    content_files,
    editions,
    environment_spans,
    figure_files,
    find_all,
    find_commands,
    format_finding,
    glossary_files,
    line_of,
    metadata_file,
    ordered,
    plural,
    read_tex,
    report,
    source_directory,
    tex_code,
)

# ---------- Writing rules ----------

LAYOUT_COMMANDS: tuple[str, ...] = (
    "vspace",
    "hspace",
    "newpage",
    "clearpage",
    "pagebreak",
    "bigskip",
    "medskip",
    "smallskip",
    "noindent",
)
# The abstract sets its line of keywords apart by hand.
ABSTRACT: str = "front/abstract.tex"
ABSTRACT_COMMANDS: tuple[str, ...] = ("medskip", "noindent")

LINE_BREAK: re.Pattern[str] = re.compile(r"\\\\")
# Where "\\" ends a row or a line of a title, not a paragraph.
LINE_BREAK_ENVIRONMENTS: tuple[str, ...] = (
    "tabular",
    "tabularx",
    "xltabular",
    "longtable",
    "tblr",
    "array",
    "tikzpicture",
    "codeblock",
)
LINE_BREAK_COMMANDS: dict[str, int] = {"missioncard": 1, **STRUCTURE_COMMANDS}

LEFTOVER: re.Pattern[str] = re.compile(
    r"\b(?:TODO|FIXME|XXX)\b|\bÀ rédiger\b|(?i:\blorem\s+ipsum\b)"
)
# The apprenticeship is over: the report is written in the past.
PRESENT_VOICE: re.Pattern[str] = re.compile(
    r"\b(?:actuellement|en cours de)\b", re.IGNORECASE
)
PRESENT_VOICE_LANGUAGE: str = "fr"

ALLOW: re.Pattern[str] = re.compile(r"%\s*style:\s*allow\s*$")


def layout_findings(
    path: Path, code: str, accepted: tuple[str, ...] = ()
) -> list[Finding]:
    """Uses of a spacing or page-breaking command, except the ``accepted`` ones."""
    return [
        Finding(path, command.line, f"manual layout: \\{name}")
        for name in LAYOUT_COMMANDS
        if name not in accepted
        for command in find_commands(code, name, 0)
    ]


def line_break_findings(path: Path, code: str) -> list[Finding]:
    """Lines with a "\\\\" outside the places where it is not a paragraph break."""
    legal: list[tuple[int, int]] = [
        span
        for name in LINE_BREAK_ENVIRONMENTS
        for span in environment_spans(code, name)
    ]
    legal += [
        (command.start, command.end) for command in find_all(code, LINE_BREAK_COMMANDS)
    ]
    lines: set[int] = {
        line_of(code, found.start())
        for found in LINE_BREAK.finditer(code)
        if not any(start <= found.start() < end for start, end in legal)
    }
    message: str = (
        "manual layout: \\\\ ends a line of text (a blank line ends a paragraph)"
    )
    return [Finding(path, line, message) for line in sorted(lines)]


def leftover_findings(path: Path, text: str) -> list[Finding]:
    """Markers of unfinished work; ``text`` keeps its comments and has no listing."""
    return [
        Finding(path, line_of(text, found.start()), f"leftover: {found.group()}")
        for found in LEFTOVER.finditer(text)
    ]


def voice_warnings(path: Path, code: str) -> list[Finding]:
    """Words of a text written in the present, while the report looks back."""
    return [
        Finding(path, line_of(code, found.start()), f"present voice: {found.group()}")
        for found in PRESENT_VOICE.finditer(code)
    ]


# ---------- Confidentiality rules ----------

ACKNOWLEDGEMENTS: str = "front/acknowledgements.tex"

# "Monsieur Jean-Paul Dupont", "Mrs Ada LOVELACE": a title, then one to three capitalised
# words. A hyphen or an apostrophe continues a word only before another capital, so that
# "Mr Smith's" gives "Smith".
CAPITAL: str = "A-ZÀ-ÖØ-ÞŒ"
APOSTROPHES: str = "'\u2019"  # the straight one and the typographic one (U+2019)
NAME_WORD: str = rf"[{CAPITAL}][^\W\d_]*(?:[-{APOSTROPHES}][{CAPITAL}][^\W\d_]*)*"
NAME_GAP: str = r"(?:[ \t~]+|[ \t~]*\n[ \t~]*)"  # spaces, ties, one line break
PERSON: re.Pattern[str] = re.compile(
    rf"\b(?:Monsieur|Madame|Mr|Mrs|Ms)\.?{NAME_GAP}"
    rf"({NAME_WORD}(?:{NAME_GAP}{NAME_WORD}){{0,2}})"
)
# A shorter family name is too often a common word: it is searched with the first name.
MIN_FAMILY_NAME: int = 5

# The top-level domain is made of letters: "vsce@2.15.0" is a version, not an address.
EMAIL: re.Pattern[str] = re.compile(r"[\w.+-]+@((?:[\w-]+\.)+[A-Za-z]{2,})\b")
# Domains reserved for documentation (RFC 2606).
EXAMPLE_DOMAINS: tuple[str, ...] = ("example.com", "example.org", "example.net")

URL: re.Pattern[str] = re.compile(r"https?://[^\s{}\\\"'<>]+")
INTERNAL_HOST_MARKS: tuple[str, ...] = (".intra", ".local", ".corp", "socgen")
IPV4: re.Pattern[str] = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}")


def squeeze(text: str) -> str:
    """One space between words, whatever separated them in the source."""
    return " ".join(text.replace("~", " ").split())


def people(root: Path, languages: Iterable[str]) -> list[str]:
    """Names that must stay out of the body of the report.

    They are read where they are allowed: the acknowledgements of each edition and the
    tutor and mentor of the cover. The author signs the report: his name is not one of them.
    """
    names: list[str] = []
    author: str = ""
    if metadata_file(root).is_file():
        metadata: str = read_tex(metadata_file(root))
        cover: list[Command] = find_all(metadata, {"reporttutor": 1, "reportmentor": 1})
        names += [squeeze(command.arguments[0]) for command in cover]
        authors: list[Command] = find_commands(metadata, "reportauthor")
        author = squeeze(authors[-1].arguments[0]) if authors else ""
    for language in languages:
        path: Path = source_directory(root) / language / ACKNOWLEDGEMENTS
        if path.is_file():
            names += [
                squeeze(found.group(1)) for found in PERSON.finditer(read_tex(path))
            ]
    return sorted(
        {name for name in names if name and name.casefold() != author.casefold()}
    )


def name_patterns(names: Iterable[str]) -> list[re.Pattern[str]]:
    """What to search for each name: its family name alone, or the whole name when that is short."""
    searched: set[str] = set()
    for name in names:
        words: list[str] = name.split()
        if sum(char.isalpha() for char in words[-1]) >= MIN_FAMILY_NAME:
            searched.add(words[-1])
        elif len(words) > 1:
            searched.add(name)
    return [
        re.compile(
            r"(?<!\w)"
            + r"[\s~]+".join(re.escape(word) for word in text.split())
            + r"(?!\w)",
            re.IGNORECASE,
        )
        for text in sorted(searched)
    ]


def is_example(domain: str) -> bool:
    """True for a domain reserved for documentation, and for its subdomains."""
    return any(
        domain == name or domain.endswith(f".{name}") for name in EXAMPLE_DOMAINS
    )


def is_internal(url: str) -> bool:
    """True when the host of ``url`` is not one of the public web."""
    try:
        host: str = urlsplit(url).hostname or ""
    except ValueError:  # not a URL after all: "http://[..."
        return False
    return IPV4.fullmatch(host) is not None or any(
        mark in host for mark in INTERNAL_HOST_MARKS
    )


def confidentiality_findings(
    path: Path, text: str, names: Iterable[re.Pattern[str]]
) -> list[Finding]:
    """Names, e-mail addresses and internal URLs in ``text``, the raw content of a file."""
    findings: list[Finding] = [
        Finding(
            path,
            line_of(text, found.start()),
            f"name of a person: {squeeze(found.group())}",
        )
        for pattern in names
        for found in pattern.finditer(text)
    ]
    findings += [
        Finding(path, line_of(text, found.start()), f"e-mail address: {found.group()}")
        for found in EMAIL.finditer(text)
        if not is_example(found.group(1).lower())
    ]
    findings += [
        Finding(path, line_of(text, found.start()), f"internal URL: {found.group()}")
        for found in URL.finditer(text)
        if is_internal(found.group())
    ]
    return findings


# ---------- The whole check ----------


def without_allowed(findings: Iterable[Finding], text: str) -> list[Finding]:
    """Drop the findings on a line of ``text`` that ends with "% style: allow"."""
    allowed: set[int] = {
        number
        for number, line in enumerate(text.split("\n"), start=1)
        if ALLOW.search(line)
    }
    return [finding for finding in findings if finding.line not in allowed]


def check_content_file(
    path: Path, name: str, language: str, names: list[re.Pattern[str]]
) -> tuple[list[Finding], list[Finding]]:
    """Errors and warnings of a content file; ``name`` is its path inside the edition."""
    text: str = path.read_text(encoding="utf-8")
    code: str = tex_code(text)
    errors: list[Finding] = layout_findings(
        path, code, ABSTRACT_COMMANDS if name == ABSTRACT else ()
    )
    errors += line_break_findings(path, code)
    errors += leftover_findings(path, blank_verbatim(text))
    errors += confidentiality_findings(
        path, text, [] if name == ACKNOWLEDGEMENTS else names
    )
    warnings: list[Finding] = (
        voice_warnings(path, code) if language == PRESENT_VOICE_LANGUAGE else []
    )
    return without_allowed(errors, text), without_allowed(warnings, text)


def check(root: Path, languages: list[str]) -> tuple[list[Finding], list[Finding]]:
    """Errors and warnings of the script for the given editions."""
    names: list[re.Pattern[str]] = name_patterns(people(root, languages))
    errors: list[Finding] = []
    warnings: list[Finding] = []
    others: list[Path] = figure_files(root)  # checked for confidentiality only
    for language in languages:
        folder: Path = source_directory(root) / language
        for path in content_files(root, language):
            name: str = path.relative_to(folder).as_posix()
            found, warned = check_content_file(path, name, language, names)
            errors += found
            warnings += warned
        others += glossary_files(root, language)
    for path in others:
        text: str = path.read_text(encoding="utf-8")
        errors += without_allowed(confidentiality_findings(path, text, names), text)
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check the writing and confidentiality rules of the authoring guide."
    )
    add_source_arguments(parser)
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        languages: list[str] = editions(args.root, args.lang)
    except SourceError as error:
        parser.error(str(error))

    errors, warnings = check(args.root, languages)
    for warning in ordered(warnings):
        print(
            format_finding(
                replace(warning, message=f"warning: {warning.message}"), args.root
            )
        )
    files: int = sum(len(content_files(args.root, language)) for language in languages)
    ok: str = f"style of {' and '.join(languages)} ({plural(files, 'content file')}"
    ok += f", {plural(len(warnings), 'warning')})" if warnings else ")"
    return report(errors, args.root, ok)


if __name__ == "__main__":
    raise SystemExit(main())
