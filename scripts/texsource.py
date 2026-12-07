"""Helpers shared by the scripts: what the LaTeX sources of the report contain.

The report is written once for two editions (see docs/authoring-guide.md):

    src/main.tex                  lists the content files with \\reportfile{<path>}
    src/<lang>/<path>.tex         the text of an edition (fr, en)
    src/<lang>/glossary/          the \\term and \\acronym entries of an edition
    src/common/                   class, diagrams, images and bibliography of both editions

This module reads those files and answers questions such as "which labels does this text
define?". It does not interpret TeX: a command is found by its name, and its arguments are
the brace groups that follow. That is enough for sources that follow the authoring guide,
with two limits to know:

    - a "%" is a comment unless a backslash escapes it, also inside \\url{...}: write "\\%"
    - a command whose braces never close is ignored: LaTeX itself stops on it

The scripts report what they find as ``Finding`` objects, printed one per line as
``path:line: message`` with the path relative to the repository root.
"""

import argparse
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
import re

REPOSITORY_ROOT: Path = Path(__file__).resolve().parents[1]

LANGUAGES: tuple[str, ...] = ("fr", "en")

# Files of an edition that main.tex reads itself, without \reportfile.
EDITION_FILES: tuple[str, ...] = (
    "metadata.tex",
    "glossary/terms.tex",
    "glossary/acronyms.tex",
)

# \includegraphics may name an image without its extension.
IMAGE_EXTENSIONS: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".pdf")
# Diagrams are read with \input{common/figures/<name>}; images are named relative to
# common/img/ (the \graphicspath of the class).
FIGURES_DIRECTORY: str = "common/figures/"
IMAGES_DIRECTORY: str = "common/img/"

# Environments whose body is printed as it is: no command and no comment inside.
VERBATIM_ENVIRONMENTS: tuple[str, ...] = ("codeblock", "lstlisting", "verbatim")

# Sectioning commands of the class and their number of mandatory arguments.
STRUCTURE_COMMANDS: dict[str, int] = {
    "reportpart": 4,
    "chapter": 1,
    "addchap": 1,
    "mission": 2,
    "section": 1,
    "subsection": 1,
    "subsubsection": 1,
}
REFERENCE_COMMANDS: tuple[str, ...] = ("cref", "Cref", "ref", "pageref")
CITATION_COMMANDS: tuple[str, ...] = (
    "cite",
    "parencite",
    "textcite",
    "autocite",
    "footcite",
)
# every form of the glossaries package that the text may use: lower case, capitalised,
# upper case, plural, and with a custom link text
GLOSSARY_COMMANDS: tuple[str, ...] = (
    "gls",
    "glspl",
    "Gls",
    "Glspl",
    "GLS",
    "GLSpl",
    "glslink",
    "Glslink",
    "glsdisp",
    "Glsdisp",
)
# \mission{<title>}{<slug>} defines the label mis:<slug>.
MISSION_PREFIX: str = "mis:"

# A comment: a "%" that no backslash escapes, up to the end of the line. Backslashes are
# read in pairs, so that the "%" of "\\%" (a line break, then a comment) starts a comment.
COMMENT: re.Pattern[str] = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
VERBATIM_BEGIN: re.Pattern[str] = re.compile(
    r"\\begin\{(" + "|".join(VERBATIM_ENVIRONMENTS) + r")\}"
)
# Between a command and its argument: spaces and one line break, never a blank line.
GAP: re.Pattern[str] = re.compile(r"[ \t]*(?:\n[ \t]*)?")

BIB_ENTRY: re.Pattern[str] = re.compile(r"@([A-Za-z]+)\s*\{\s*([^\s,{}=]+)\s*,")
BIB_FIELD: re.Pattern[str] = re.compile(r"[\s,]*([A-Za-z][\w-]*)\s*=\s*")
BIB_BARE_VALUE: re.Pattern[str] = re.compile(r"[^\s,}]*")
BIB_COMMENT_LINE: re.Pattern[str] = re.compile(r"^[ \t]*%.*$", re.MULTILINE)
# @string, @preamble and @comment are not entries.
BIB_NOT_ENTRIES: tuple[str, ...] = ("string", "preamble", "comment")


# ---------- Comments and listings ----------


def _lines(text: str) -> Iterator[tuple[str, str, bool]]:
    """Yield ``(line, code, verbatim)`` for each line of ``text``.

    ``code`` is the line without its comment. ``verbatim`` is True for the body of a
    listing: there a "%" is a character like any other, and ``code`` is the whole line.
    """
    inside: str = ""  # name of the listing environment being read
    for line in text.split("\n"):
        if inside and f"\\end{{{inside}}}" not in line:
            yield line, line, True
            continue
        code: str = COMMENT.sub(r"\1", line)
        yield line, code, False
        inside = "" if inside else _listing_opened_by(line, code)


def _listing_opened_by(line: str, code: str) -> str:
    """Name of the listing environment that a line opens and does not close, or "".

    The \\begin is searched in the code of the line, so that a listing that is commented
    out does not start; its \\end in the whole line, where a "%" is no comment any more.
    """
    begin: re.Match[str] | None = VERBATIM_BEGIN.search(code)
    if begin is None or f"\\end{{{begin.group(1)}}}" in line[begin.end() :]:
        return ""
    return begin.group(1)


def strip_comments(text: str) -> str:
    """``text`` without its TeX comments; every line keeps its number.

    The body of a listing is kept whole: SAS macros and Python formats use "%".
    """
    return "\n".join(code for _, code, _ in _lines(text))


def blank_verbatim(text: str) -> str:
    """``text`` with the body of each listing replaced by empty lines."""
    return "\n".join("" if verbatim else line for line, _, verbatim in _lines(text))


def tex_code(text: str) -> str:
    """What TeX executes: ``text`` without comments and without the body of listings."""
    return "\n".join("" if verbatim else code for _, code, verbatim in _lines(text))


def read_tex(path: Path) -> str:
    """The code of a .tex file: see ``tex_code``."""
    return tex_code(path.read_text(encoding="utf-8"))


def read_all(paths: Iterable[Path]) -> dict[Path, str]:
    """The code of several .tex files, by path."""
    return {path: read_tex(path) for path in paths}


def line_of(text: str, index: int) -> int:
    """Line number, from 1, of the character at ``index``."""
    return text.count("\n", 0, index) + 1


# ---------- Commands and their arguments ----------


@dataclass(frozen=True)
class Command:
    """One use of a command, or the \\begin of an environment, with its arguments."""

    name: str  # without the backslash; the name of the environment for a \begin
    starred: bool  # \section*{...}
    options: tuple[str, ...]  # content of the [...] groups
    arguments: tuple[str, ...]  # content of the mandatory {...} groups
    start: int  # index of the backslash in the text
    end: int  # index just after the last argument
    line: int  # line of the backslash, from 1


def _group_end(text: str, start: int) -> int:
    """Index just after the group that opens at ``start``, or -1 when it never closes.

    The group is "{...}" or "[...]". Braces nest; a "]" inside braces does not close an
    optional argument; an escaped character ("\\{", "\\]") is skipped.
    """
    closing: str = "}" if text[start] == "{" else "]"
    depth: int = 0  # braces opened inside the group and not closed yet
    index: int = start + 1
    while index < len(text):
        char: str = text[index]
        if char == "\\":
            index += 2
            continue
        if char == closing and depth == 0:
            return index + 1
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth < 0:  # "[" was not an optional argument: its group ends first
                return -1
        index += 1
    return -1


def _arguments(
    text: str, index: int, count: int
) -> tuple[list[str], list[str], int] | None:
    """Read ``count`` mandatory arguments from ``index``.

    Optional arguments may stand before any of them: \\label[type]{name},
    \\begin{codeblock}[options]{language}{caption}{label}. Returns the options, the
    arguments and the index after the last one, or None when an argument is missing.
    """
    options: list[str] = []
    arguments: list[str] = []
    while len(arguments) < count:
        gap: re.Match[str] | None = GAP.match(text, index)
        index = gap.end() if gap else index
        if index >= len(text) or text[index] not in "[{":
            return None
        end: int = _group_end(text, index)
        if end < 0:
            return None
        group: list[str] = arguments if text[index] == "{" else options
        group.append(text[index + 1 : end - 1])
        index = end
    return options, arguments, index


def _is_escaped(text: str, index: int) -> bool:
    """True when the backslash at ``index`` is the second half of a "\\\\"."""
    backslashes: int = 0
    while index > backslashes and text[index - backslashes - 1] == "\\":
        backslashes += 1
    return backslashes % 2 == 1


def _occurrences(text: str, pattern: str, name: str, count: int) -> list[Command]:
    """Matches of ``pattern`` (one group: the star) followed by ``count`` arguments."""
    found: list[Command] = []
    for match in re.finditer(pattern, text):
        if _is_escaped(text, match.start()):
            continue
        parsed: tuple[list[str], list[str], int] | None = _arguments(
            text, match.end(), count
        )
        if parsed is None:
            continue
        options, arguments, end = parsed
        found.append(
            Command(
                name=name,
                starred=bool(match.group(1)),
                options=tuple(options),
                arguments=tuple(arguments),
                start=match.start(),
                end=end,
                line=line_of(text, match.start()),
            )
        )
    return found


def find_commands(text: str, name: str, arguments: int = 1) -> list[Command]:
    """Uses of ``\\name`` in ``text``, each with its ``arguments`` mandatory arguments.

    ``text`` must be free of comments (``tex_code``). ``\\gls`` does not match ``\\glspl``;
    a use that lacks an argument is not returned.
    """
    pattern: str = rf"\\{re.escape(name)}(?![A-Za-z@])(\*?)"
    return _occurrences(text, pattern, name, arguments)


def find_environments(text: str, name: str, arguments: int = 0) -> list[Command]:
    """Each ``\\begin{name}`` of ``text`` with the ``arguments`` that follow it."""
    pattern: str = rf"\\begin\{{{re.escape(name)}(\*?)\}}"
    return _occurrences(text, pattern, name, arguments)


def find_all(text: str, signatures: Mapping[str, int]) -> list[Command]:
    """Uses of several commands (name -> number of arguments), in the order of the text."""
    found: list[Command] = [
        command
        for name, count in signatures.items()
        for command in find_commands(text, name, count)
    ]
    return sorted(found, key=lambda command: command.start)


def environment_spans(text: str, name: str) -> list[tuple[int, int]]:
    """Start and end index of each ``name`` environment; one that never ends runs to the end."""
    spans: list[tuple[int, int]] = []
    depth: int = 0
    start: int = 0
    for match in re.finditer(rf"\\(begin|end)\{{{re.escape(name)}\*?\}}", text):
        if match.group(1) == "begin":
            if depth == 0:
                start = match.start()
            depth += 1
        elif depth > 0:
            depth -= 1
            if depth == 0:
                spans.append((start, match.end()))
    if depth > 0:
        spans.append((start, len(text)))
    return spans


# ---------- What a text defines and uses ----------


@dataclass(frozen=True)
class Occurrence:
    """A value read in a source (a label, a key, a file name) and the line where it is."""

    value: str
    line: int


def _keys(text: str, names: Iterable[str]) -> list[Occurrence]:
    """Keys of the first argument of the commands ``names``: \\cite{a, b} gives a and b."""
    return [
        Occurrence(key.strip(), command.line)
        for command in find_all(text, dict.fromkeys(names, 1))
        for key in command.arguments[0].split(",")
        if key.strip()
    ]


def structure(text: str) -> list[Command]:
    """Headings of ``text``, in order: parts, chapters, missions, sections."""
    return find_all(text, STRUCTURE_COMMANDS)


def labels(text: str) -> list[Occurrence]:
    """Labels that ``text`` defines, in order.

    A label comes from \\label{<name>}, from \\mission{<title>}{<slug>} (mis:<slug>) or
    from the last argument of \\begin{codeblock}{<language>}{<caption>}{<label>}.
    """
    found: list[tuple[Command, str]] = [
        (command, command.arguments[0]) for command in find_commands(text, "label")
    ]
    found += [
        (command, MISSION_PREFIX + command.arguments[1].strip())
        for command in find_commands(text, "mission", 2)
    ]
    found += [
        (command, command.arguments[2])
        for command in find_environments(text, "codeblock", 3)
    ]
    found.sort(key=lambda pair: pair[0].start)
    return [
        Occurrence(name.strip(), command.line)
        for command, name in found
        if name.strip()
    ]


def references(text: str) -> list[Occurrence]:
    """Labels that ``text`` refers to with \\cref, \\Cref, \\ref or \\pageref."""
    return _keys(text, REFERENCE_COMMANDS)


def citations(text: str) -> list[Occurrence]:
    """Bibliography keys that ``text`` cites."""
    return _keys(text, CITATION_COMMANDS)


def glossary_uses(text: str) -> list[Occurrence]:
    """Glossary keys that ``text`` uses with \\gls, \\glslink or one of their variants."""
    return _keys(text, GLOSSARY_COMMANDS)


def graphics(text: str) -> list[Occurrence]:
    """Diagrams and images that ``text`` includes, in order, named as in the source.

    A diagram is \\input{common/figures/<name>}; an image is the target of
    \\includegraphics or \\screenshot. Any other \\input is not a graphic.
    """
    found: list[Occurrence] = []
    for command in find_all(text, {"input": 1, "includegraphics": 1, "screenshot": 1}):
        target: str = command.arguments[0].strip()
        if command.name != "input" or is_figure(target):
            found.append(Occurrence(target, command.line))
    return found


def is_figure(target: str) -> bool:
    """True when a target of ``graphics`` is a diagram of common/figures/."""
    return target.startswith(FIGURES_DIRECTORY)


def logos(text: str) -> list[Occurrence]:
    """Images of \\reportlogos{<file>|<height>, <file>|<height>, ...} (common/metadata.tex)."""
    return [
        Occurrence(item.split("|")[0].strip(), command.line)
        for command in find_commands(text, "reportlogos")
        for item in command.arguments[0].split(",")
        if item.strip()
    ]


@dataclass(frozen=True)
class GlossaryEntry:
    """A \\term{<key>}{<name>}{<description>} or \\acronym{<key>}{<short>}{<long>}{<description>}."""

    kind: str  # "term" or "acronym"
    key: str
    text: str  # everything after the key: another entry may be used there
    line: int


def glossary_entries(text: str) -> list[GlossaryEntry]:
    """Entries that a glossary file defines, in order."""
    return [
        GlossaryEntry(
            kind=command.name,
            key=command.arguments[0].strip(),
            text=" ".join(command.arguments[1:]),
            line=command.line,
        )
        for command in find_all(text, {"term": 3, "acronym": 4})
    ]


def located(
    texts: Mapping[Path, str], extract: Callable[[str], list[Occurrence]]
) -> list[tuple[Path, Occurrence]]:
    """What ``extract`` finds in each text, with the file it comes from."""
    return [(path, item) for path, text in texts.items() for item in extract(text)]


# ---------- Bibliography ----------


@dataclass(frozen=True)
class BibField:
    value: str  # without the braces or quotes around it
    line: int


@dataclass(frozen=True)
class BibEntry:
    kind: str  # "online", "book"... in lower case
    key: str
    line: int
    fields: dict[str, BibField]  # by field name in lower case

    @property
    def aliases(self) -> list[str]:
        """Former keys of the entry (``ids = {a, b}``): citing one of them still works."""
        if "ids" not in self.fields:
            return []
        return [
            key.strip() for key in self.fields["ids"].value.split(",") if key.strip()
        ]

    @property
    def names(self) -> list[str]:
        """Every key that cites the entry: its own, then its aliases."""
        return [self.key, *self.aliases]


def _bib_value(text: str, index: int, end: int) -> tuple[str, int]:
    """Read the field value at ``index``: {braced}, "quoted" or bare.

    Returns the value and the index after it; a value that never closes runs to ``end``.
    """
    if text.startswith("{", index):
        close: int = _group_end(text, index)
    elif text.startswith('"', index):
        close = text.find('"', index + 1, end) + 1
    else:
        bare: re.Match[str] | None = BIB_BARE_VALUE.match(text, index, end)
        return (bare.group(), bare.end()) if bare else ("", end)
    if close <= 0:
        return text[index + 1 : end], end
    return text[index + 1 : close - 1], close


def _bib_fields(text: str, index: int, end: int) -> dict[str, BibField]:
    """Fields of the entry whose body runs from ``index`` to ``end``."""
    fields: dict[str, BibField] = {}
    while field := BIB_FIELD.match(text, index, end):
        value, index = _bib_value(text, field.end(), end)
        line: int = line_of(text, field.start(1))
        fields.setdefault(field.group(1).lower(), BibField(value, line))
    return fields


def parse_bib(text: str) -> list[BibEntry]:
    """Entries of a .bib file, in order.

    Only a line that starts with "%" is a comment here: a "%" inside a field belongs to
    its value (a URL may contain "%20").
    """
    text = BIB_COMMENT_LINE.sub("", text)
    entries: list[BibEntry] = []
    # index after the last entry read: nothing inside it starts another one
    done: int = 0
    for match in BIB_ENTRY.finditer(text):
        kind: str = match.group(1).lower()
        if match.start() < done or kind in BIB_NOT_ENTRIES:
            continue
        close: int = _group_end(text, text.index("{", match.start()))
        body_end: int = close - 1 if close > 0 else len(text)
        done = body_end
        entries.append(
            BibEntry(
                kind=kind,
                key=match.group(2),
                line=line_of(text, match.start()),
                fields=_bib_fields(text, match.end(), body_end),
            )
        )
    return entries


def read_bib(path: Path) -> list[BibEntry]:
    """Entries of a .bib file."""
    return parse_bib(path.read_text(encoding="utf-8"))


# ---------- Files of the repository ----------


class SourceError(Exception):
    """The sources of the report are not where the script looks for them."""


def source_directory(root: Path) -> Path:
    return root / "src"


def editions(root: Path, requested: Sequence[str] | None = None) -> list[str]:
    """Languages to work on: the requested ones, or every edition that has a folder.

    The English edition is written after the French one: a script must run on whichever
    exists. Raises ``SourceError`` when a requested edition, or the report itself, is absent.
    """
    source: Path = source_directory(root)
    if not (source / "main.tex").is_file():
        raise SourceError(f"{source / 'main.tex'} not found: is --root the repository?")
    existing: list[str] = [
        language for language in LANGUAGES if (source / language).is_dir()
    ]
    if not existing:
        raise SourceError(
            f"no edition under {source}: expected one of {', '.join(LANGUAGES)}"
        )
    if not requested:
        return existing
    for language in requested:
        if language not in existing:
            raise SourceError(
                f"no '{language}' edition: {source / language} does not exist"
            )
    return [language for language in existing if language in requested]


def report_paths(root: Path) -> list[Occurrence]:
    """Paths listed by \\reportfile{<path>} in main.tex, in order, with their line there."""
    main: str = read_tex(source_directory(root) / "main.tex")
    return [
        Occurrence(command.arguments[0].strip(), command.line)
        for command in find_commands(main, "reportfile")
    ]


def content_file(root: Path, language: str, path: str) -> Path:
    """File that \\reportfile{<path>} reads for an edition."""
    return source_directory(root) / language / f"{path}.tex"


def content_files(root: Path, language: str) -> list[Path]:
    """Content files of an edition that exist, in the order of main.tex.

    A file that is listed and missing is reported by check_structure.py; the other
    scripts work on what is there.
    """
    files: list[Path] = [
        content_file(root, language, item.value) for item in report_paths(root)
    ]
    return [path for path in dict.fromkeys(files) if path.is_file()]


def glossary_files(root: Path, language: str) -> list[Path]:
    """Glossary files of an edition that exist: terms, then acronyms."""
    folder: Path = source_directory(root) / language / "glossary"
    files: list[Path] = [folder / "terms.tex", folder / "acronyms.tex"]
    return [path for path in files if path.is_file()]


def figure_files(root: Path) -> list[Path]:
    """Diagrams shared by the editions: src/common/figures/*.tex."""
    return sorted((source_directory(root) / FIGURES_DIRECTORY).glob("*.tex"))


def image_files(root: Path) -> list[Path]:
    """Images shared by the editions: every image file under src/common/img/."""
    folder: Path = source_directory(root) / IMAGES_DIRECTORY
    return sorted(
        path
        for path in folder.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def bibliography_files(root: Path) -> list[Path]:
    """Bibliography files shared by the editions: src/common/bibliography/*.bib."""
    return sorted((source_directory(root) / "common" / "bibliography").glob("*.bib"))


def metadata_file(root: Path) -> Path:
    """Metadata shared by the editions: author, tutor, mentor, logos."""
    return source_directory(root) / "common" / "metadata.tex"


def resolve_figure(root: Path, target: str) -> Path:
    """File read by \\input{<target>}: TeX adds ".tex" when the name has no extension."""
    path: Path = source_directory(root) / target
    return path if path.suffix else path.with_name(path.name + ".tex")


def resolve_image(root: Path, target: str) -> Path | None:
    """File shown by \\includegraphics{<target>}, or None when there is none.

    The target is relative to common/img/ (or to src/), with or without its extension.
    """
    source: Path = source_directory(root)
    for base in (source / IMAGES_DIRECTORY, source):
        path: Path = base / target
        candidates: list[Path] = [
            path,
            *(path.with_name(path.name + ext) for ext in IMAGE_EXTENSIONS),
        ]
        for candidate in candidates:
            if candidate.is_file():
                return candidate
    return None


# ---------- Findings and command line ----------


@dataclass(frozen=True)
class Finding:
    """A problem found by a check."""

    file: Path
    line: int  # from 1; 0 when the finding is about the whole file
    message: str


def display_path(path: Path, root: Path) -> str:
    """``path`` relative to the repository root when it is inside, as it is otherwise."""
    return path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)


def format_finding(finding: Finding, root: Path) -> str:
    """``path:line: message``, or ``path: message`` for a finding about the whole file."""
    where: str = display_path(finding.file, root)
    if finding.line:
        where += f":{finding.line}"
    return f"{where}: {finding.message}"


def plural(count: int, noun: str) -> str:
    """Count and noun, in the plural when needed: "1 file", "3 files"."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def ordered(findings: Iterable[Finding]) -> list[Finding]:
    """Findings without duplicates, by file and line.

    Those of one line keep the order in which the check produced them.
    """
    return sorted(
        dict.fromkeys(findings), key=lambda finding: (finding.file, finding.line)
    )


def report(findings: Iterable[Finding], root: Path, ok: str) -> int:
    """Print the findings, one per line, then a one-line summary.

    Returns the exit status of the script: 1 when there is a finding, 0 otherwise.
    """
    found: list[Finding] = ordered(findings)
    for finding in found:
        print(format_finding(finding, root))
    if not found:
        print(f"ok: {ok}")
        return 0
    files: int = len({finding.file for finding in found})
    print(f"error: {plural(len(found), 'finding')} in {plural(files, 'file')}")
    return 1


def add_source_arguments(parser: argparse.ArgumentParser) -> None:
    """Options shared by the scripts that read the sources: --root and --lang."""
    add_root_argument(parser)
    parser.add_argument(
        "--lang",
        action="append",
        choices=LANGUAGES,
        help="edition to work on; may be repeated (default: every edition under src/)",
    )


def add_root_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--root",
        type=Path,
        default=REPOSITORY_ROOT,
        help="root of the repository (default: the parent of scripts/)",
    )
