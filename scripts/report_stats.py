"""Print the size of an edition of the report, part by part and chapter by chapter.

From the repository root:

    uv run scripts/report_stats.py                       # the French edition, or the one that exists
    uv run scripts/report_stats.py --lang en
    uv run scripts/report_stats.py --format markdown     # a table for the README

The table is built from the sources, in the order of src/main.tex. Each row counts:

    missions    \\mission
    figures     figure environments
    tables      table, longtable and xltabular environments
    listings    codeblock environments
    glossary    uses of \\gls, \\glspl, \\Gls, \\Glspl and \\glslink
    citations   keys cited with \\cite
    words       words of text

The row of a part is the sum of its chapters and of what stands before the first of them.

The number of words is an approximation. Comments and listings are left out, a command
gives way to its arguments (\\textbf{mot} is "mot", \\gls{kedro} is one word), and the
arguments that are not text are dropped: labels, references, citations, file names, URLs,
column definitions of tables. A word is what stands between two spaces and has a letter or
a digit.

Exit status: 0; 2 when the sources are not found.
"""

import argparse
from collections.abc import Iterable, Iterator
from dataclasses import astuple, dataclass, field
import re

from texsource import (
    CITATION_COMMANDS,
    LANGUAGES,
    REFERENCE_COMMANDS,
    Command,
    SourceError,
    add_root_argument,
    citations,
    content_files,
    editions,
    find_all,
    find_commands,
    find_environments,
    glossary_uses,
    read_tex,
)

COLUMNS: tuple[str, ...] = (
    "Missions",
    "Figures",
    "Tables",
    "Listings",
    "Glossary",
    "Citations",
    "Words",
)
TABLE_ENVIRONMENTS: tuple[str, ...] = ("table", "longtable", "xltabular")
# Commands that start a part or a chapter, with their number of arguments.
PART: str = "reportpart"
HEADINGS: dict[str, int] = {PART: 4, "chapter": 1, "addchap": 1}
# Title of the row for what stands before the first \reportpart.
FRONT_MATTER: str = "Front matter"

# What a reader sees of a command: its number of arguments and those that are text.
# A command that is not listed here shows all its arguments.
NOT_TEXT: tuple[str, ...] = (
    "label",
    "input",
    "includegraphics",
    "screenshot",
    "url",
    "vspace",
    "hspace",
)
COMMAND_TEXT: dict[str, tuple[int, tuple[int, ...]]] = {
    **dict.fromkeys((*NOT_TEXT, *REFERENCE_COMMANDS, *CITATION_COMMANDS), (1, ())),
    "rule": (2, ()),
    "href": (2, (1,)),
    "link": (2, (1,)),
    "glslink": (2, (1,)),
    "textcolor": (2, (1,)),
    "mission": (2, (0,)),
    PART: (4, (1, 2, 3)),
}
# The same for the arguments of \begin{...}: column definitions, language and label.
ENVIRONMENT_TEXT: dict[str, tuple[int, tuple[int, ...]]] = {
    "tabular": (1, ()),
    "longtable": (1, ()),
    "tabularx": (2, ()),
    "xltabular": (2, ()),
    "minipage": (1, ()),
    "codeblock": (3, (1,)),
}
ENVIRONMENT_MARKUP: re.Pattern[str] = re.compile(
    r"\\(?:begin|end)\{[^{}]*\}(?:\[[^\]]*\])?"
)
# "period = {...}" in a \missioncard
CARD_KEY: re.Pattern[str] = re.compile(r"\b[a-z]+\s*=\s*(?=\{)")
COMMAND_NAME: re.Pattern[str] = re.compile(r"\\[A-Za-z@]+\*?")
ESCAPED: re.Pattern[str] = re.compile(r"\\(.)")  # \% \& \_ \#
SEPARATORS: re.Pattern[str] = re.compile(
    r"[\[\]$&~]"
)  # of optional arguments, formulas, cells and words


# ---------- Words ----------


def _replace(text: str, spans: list[tuple[int, int, str]]) -> str:
    """Replace each ``(start, end, replacement)``; a span inside another one is skipped."""
    pieces: list[str] = []
    done: int = 0
    for start, end, replacement in sorted(spans):
        if start >= done:
            pieces += [text[done:start], replacement or " "]
            done = end
    return "".join(pieces) + text[done:]


def _reduce(code: str) -> str:
    """Replace the outermost commands of COMMAND_TEXT and ENVIRONMENT_TEXT by their text."""
    spans: list[tuple[int, int, str]] = []
    for name, (count, kept) in COMMAND_TEXT.items():
        for command in find_commands(code, name, count):
            shown: str = " ".join(command.arguments[index] for index in kept)
            spans.append((command.start, command.end, shown))
    for name, (count, kept) in ENVIRONMENT_TEXT.items():
        for command in find_environments(code, name, count):
            shown = " ".join(command.arguments[index] for index in kept)
            spans.append((command.start, command.end, shown))
    return _replace(code, spans)


def plain_text(code: str) -> str:
    """``code`` (without comments and listings) as a reader sees it, approximately."""
    while (reduced := _reduce(code)) != code:  # a command may stand inside another one
        code = reduced
    text: str = ENVIRONMENT_MARKUP.sub(" ", code)
    text = CARD_KEY.sub(" ", text)
    text = text.replace("\\\\", " ").replace("\\,", "")
    text = COMMAND_NAME.sub(" ", text)
    text = ESCAPED.sub(r"\1", text)
    text = text.replace("}{", " ")  # two arguments in a row are two pieces of text
    text = text.replace("{", "").replace("}", "")
    return " ".join(SEPARATORS.sub(" ", text).split())


def count_words(code: str) -> int:
    """Number of words of ``code``: see ``plain_text``."""
    return sum(
        any(char.isalnum() for char in word) for word in plain_text(code).split()
    )


# ---------- Counts ----------


@dataclass(frozen=True)
class Counts:
    """One row of the table, in the order of COLUMNS."""

    missions: int = 0
    figures: int = 0
    tables: int = 0
    listings: int = 0
    glossary: int = 0
    citations: int = 0
    words: int = 0

    def __add__(self, other: "Counts") -> "Counts":
        return Counts(
            *(one + two for one, two in zip(astuple(self), astuple(other), strict=True))
        )


def count(code: str) -> Counts:
    """What a piece of code contains."""
    return Counts(
        missions=len(find_commands(code, "mission", 2)),
        figures=len(find_environments(code, "figure")),
        tables=sum(len(find_environments(code, name)) for name in TABLE_ENVIRONMENTS),
        listings=len(find_environments(code, "codeblock")),
        glossary=len(glossary_uses(code)),
        citations=len(citations(code)),
        words=count_words(code),
    )


@dataclass
class Chapter:
    title: str
    counts: Counts = field(default_factory=Counts)


@dataclass
class Part:
    title: str
    opening: Counts = field(default_factory=Counts)  # before the first chapter
    chapters: list[Chapter] = field(default_factory=list)

    @property
    def counts(self) -> Counts:
        return sum((chapter.counts for chapter in self.chapters), self.opening)


def _add(part: Part, counts: Counts) -> None:
    """Add ``counts`` to the last chapter of ``part``, or to its opening when it has none."""
    if part.chapters:
        part.chapters[-1].counts += counts
    else:
        part.opening += counts


def outline(codes: Iterable[str]) -> list[Part]:
    """Parts and chapters of an edition, from the code of its content files in order.

    A \\reportpart{<theme>}{<title>}... starts a part, a \\chapter{<title>} or an
    \\addchap{<title>} a chapter; what follows, up to the next of them, is counted there,
    from one file to the next.
    """
    parts: list[Part] = [Part(FRONT_MATTER)]
    for code in codes:
        headings: list[Command] = find_all(code, HEADINGS)
        cuts: list[int] = [*(heading.start for heading in headings), len(code)]
        _add(parts[-1], count(code[: cuts[0]]))
        for heading, end in zip(headings, cuts[1:], strict=True):
            if heading.name == PART:
                parts.append(Part(plain_text(heading.arguments[1])))
            else:
                parts[-1].chapters.append(Chapter(plain_text(heading.arguments[0])))
            _add(parts[-1], count(code[heading.start : end]))
    return [part for part in parts if part.chapters or part.counts != Counts()]


# ---------- Table ----------


def rows(parts: list[Part]) -> list[tuple[str, Counts, bool]]:
    """Rows of the table: title, counts, and True for a part or the total."""
    table: list[tuple[str, Counts, bool]] = []
    for part in parts:
        table.append((part.title, part.counts, True))
        table += [(chapter.title, chapter.counts, False) for chapter in part.chapters]
    table.append(("Total", sum((part.counts for part in parts), Counts()), True))
    return table


def format_text(parts: list[Part]) -> str:
    """The table as aligned text; the chapters are indented under their part."""
    table: list[tuple[str, Counts]] = [
        (title if main else f"  {title}", counts) for title, counts, main in rows(parts)
    ]
    width: int = max(len(title) for title, _ in table)
    lines: list[str] = ["  ".join(["Part / chapter".ljust(width), *COLUMNS])]
    lines.append("  ".join(["-" * width, *("-" * len(column) for column in COLUMNS)]))
    for title, counts in table:
        cells: Iterator[str] = (
            str(value).rjust(len(column))
            for value, column in zip(astuple(counts), COLUMNS, strict=True)
        )
        lines.append("  ".join([title.ljust(width), *cells]))
    return "\n".join(lines)


def format_markdown(parts: list[Part]) -> str:
    """The table in Markdown; the parts and the total are in bold."""
    lines: list[str] = ["| Part / chapter | " + " | ".join(COLUMNS) + " |"]
    lines.append("| --- |" + " ---: |" * len(COLUMNS))
    for title, counts, main in rows(parts):
        cells: list[str] = [title, *(str(value) for value in astuple(counts))]
        if main:
            cells = [f"**{cell}**" for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Print the size of an edition, part by part and chapter by chapter."
    )
    add_root_argument(parser)
    parser.add_argument(
        "--lang",
        choices=LANGUAGES,
        help="edition (default: fr, or the one that exists)",
    )
    parser.add_argument(
        "--format", choices=("text", "markdown"), default="text", help="default: text"
    )
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        language: str = editions(args.root, [args.lang] if args.lang else None)[0]
    except SourceError as error:
        parser.error(str(error))

    parts: list[Part] = outline(
        read_tex(path) for path in content_files(args.root, language)
    )
    print(format_markdown(parts) if args.format == "markdown" else format_text(parts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
