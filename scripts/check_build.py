"""Check a built edition of the report: the LaTeX log and the PDF.

From the repository root, after a build:

    uv run scripts/check_build.py --log build/fr/apprenticeship-report-fr.log \\
        --pdf build/fr/apprenticeship-report-fr.pdf
    uv run scripts/check_build.py --log report.log --pdf report.pdf \\
        --min-pages 80 --expect "Rapport d'alternance" --expect "Sup Galilée"

The log fails the check when it contains:
    - an undefined reference or citation
    - a label defined several times
    - a "Missing character": a glyph that the font does not have
    - an "Overfull \\hbox" wider than --max-overfull points (default 2.0)
  The other warnings are counted by type and printed as a short table; underfull boxes
  are ignored.

The PDF, read with Poppler (pdfinfo, pdffonts, pdftotext), fails the check when:
    - it has fewer pages than --min-pages (default 1)
    - its Title or its Author is not set in the metadata
    - a font is not embedded
    - no text can be extracted, or a text given with --expect is not found
    - a page contains "??", what LaTeX prints for a reference that it could not resolve

Exit status: 1 when a check fails, 0 otherwise; 2 when a file or Poppler is missing.
"""

import argparse
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

from texsource import Finding, add_root_argument, plural, report

POPPLER: tuple[str, ...] = ("pdfinfo", "pdffonts", "pdftotext")
# A command line of Poppler in, what it prints out: the tests replace it.
Runner = Callable[[list[str]], str]

# ---------- The log ----------

# TeX cuts the lines of its log at this width, in bytes: a longer message continues on the
# next line.
LOG_WIDTH: int = 79

# LaTeX quotes a key as `key', biblatex as 'key'.
UNDEFINED: re.Pattern[str] = re.compile(
    r"Warning: (Hyper reference|Reference|Citation) [`'](.+?)' on page (\d+) undefined"
)
MULTIPLY_DEFINED: re.Pattern[str] = re.compile(
    r"Warning: Label [`'](.+?)' multiply defined"
)
MISSING_CHARACTER: re.Pattern[str] = re.compile(r"Missing character: (.*)")
OVERFULL_HBOX: re.Pattern[str] = re.compile(
    r"Overfull \\hbox \(([\d.]+)pt too wide\) (.*)"
)
OVERFULL_VBOX: re.Pattern[str] = re.compile(r"Overfull \\vbox")
WARNING: re.Pattern[str] = re.compile(
    r"^(LaTeX(?: Font)? Warning|(?:Package|Class|Module) \S+ Warning):"
)
# The last lines of a log repeat what the warnings above already said one by one.
SUMMARIES: tuple[str, ...] = (
    "There were undefined references",
    "There were multiply-defined labels",
)


def log_lines(log: bytes) -> list[tuple[int, str]]:
    """Messages of a LaTeX log, each with the number of its first line.

    A line of exactly ``LOG_WIDTH`` bytes was cut by TeX: it is joined to the next one.
    The cut may fall inside a character, so the bytes are joined before they are decoded.
    """
    messages: list[tuple[int, str]] = []
    start: int = 1  # number of the first line of the message being read
    parts: list[bytes] = []
    for number, line in enumerate(log.splitlines(), start=1):
        parts.append(line)
        if len(line) != LOG_WIDTH:
            messages.append((start, b"".join(parts).decode("utf-8", errors="replace")))
            start, parts = number + 1, []
    if parts:
        messages.append((start, b"".join(parts).decode("utf-8", errors="replace")))
    return messages


def check_log(log: Path, max_overfull: float) -> tuple[list[Finding], Counter[str]]:
    """Findings of a log, and the number of its other warnings by type."""
    findings: list[Finding] = []
    others: Counter[str] = Counter()
    for number, message in log_lines(log.read_bytes()):
        if found := UNDEFINED.search(message):
            kind: str = "citation" if found[1] == "Citation" else "reference"
            what: str = f"undefined {kind} '{found[2]}' (page {found[3]})"
            findings.append(Finding(log, number, what))
        elif found := MULTIPLY_DEFINED.search(message):
            findings.append(
                Finding(log, number, f"label '{found[1]}' is defined several times")
            )
        elif found := MISSING_CHARACTER.search(message):
            findings.append(Finding(log, number, f"missing character: {found[1]}"))
        elif found := OVERFULL_HBOX.search(message):
            if float(found[1]) > max_overfull:
                where: str = f"Overfull \\hbox, {found[1]}pt too wide {found[2]}"
                findings.append(Finding(log, number, where.rstrip()))
            else:
                others[f"Overfull \\hbox, at most {max_overfull:g}pt"] += 1
        elif OVERFULL_VBOX.search(message):
            others["Overfull \\vbox"] += 1
        elif (found := WARNING.match(message)) and not any(
            summary in message for summary in SUMMARIES
        ):
            others[found[1]] += 1
    return findings, others


def print_other_warnings(others: Counter[str]) -> None:
    """The warnings that do not fail the check, by type, the most frequent first."""
    if not others:
        return
    print("other warnings of the log (they do not fail the check):")
    for kind, count in sorted(others.items(), key=lambda item: (-item[1], item[0])):
        print(f"{count:6}  {kind}")


# ---------- The PDF ----------

# A row of pdffonts has at least: name, type, encoding, emb, sub, uni, and the two numbers
# of the object ID; "emb" is the fifth column from the right.
PDFFONTS_COLUMNS: int = 8
PDFFONTS_EMBEDDED: int = -5


def run_poppler(command: list[str]) -> str:
    """Run a Poppler tool and return what it prints."""
    done: subprocess.CompletedProcess[bytes] = subprocess.run(
        command, capture_output=True, check=True
    )
    return done.stdout.decode("utf-8", errors="replace")


def parse_pdfinfo(output: str) -> dict[str, str]:
    """Fields printed by ``pdfinfo``, one "Name:   value" per line."""
    fields: dict[str, str] = {}
    for line in output.splitlines():
        name, separator, value = line.partition(":")
        if separator:
            fields[name.strip()] = value.strip()
    return fields


def fonts_not_embedded(output: str) -> list[str]:
    """Names of the fonts that ``pdffonts`` lists as not embedded.

    The table has two header lines, then one font per line:

        name                    type          encoding     emb sub uni object ID
        ABCDEF+Inter-Regular    CID Type 0C   Identity-H   yes yes yes     53  0

    A type may be several words, so the columns are counted from the right.
    """
    missing: list[str] = []
    for line in output.splitlines()[2:]:
        columns: list[str] = line.split()
        if len(columns) >= PDFFONTS_COLUMNS and columns[PDFFONTS_EMBEDDED] != "yes":
            missing.append(columns[0])
    return missing


# The typographic apostrophe (U+2019), written as an escape: it looks like the straight one.
APOSTROPHE: str = "\u2019"


def normalise(text: str) -> str:
    """Same characters and single spaces, so that a phrase is found across a line break."""
    return " ".join(
        unicodedata.normalize("NFKC", text).replace(APOSTROPHE, "'").split()
    )


def text_findings(pdf: Path, text: str, expected: Sequence[str]) -> list[Finding]:
    """Problems of the text that ``pdftotext`` extracts; pages are separated by form feeds."""
    if not any(char.isalnum() for char in text):
        return [Finding(pdf, 0, "no text can be extracted")]
    plain: str = normalise(text)
    findings: list[Finding] = [
        Finding(pdf, 0, f"expected text not found: {phrase}")
        for phrase in expected
        if normalise(phrase) not in plain
    ]
    findings += [
        Finding(pdf, 0, f"page {number}: '??' left by an unresolved reference")
        for number, page in enumerate(text.split("\f"), start=1)
        if "??" in page
    ]
    return findings


def check_pdf(
    pdf: Path, run: Runner, min_pages: int, expected: Sequence[str]
) -> list[Finding]:
    """Findings of a PDF: pages, metadata, fonts and text."""
    try:
        info: dict[str, str] = parse_pdfinfo(
            run(["pdfinfo", "-enc", "UTF-8", str(pdf)])
        )
        fonts: str = run(["pdffonts", str(pdf)])
        text: str = run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"])
    except subprocess.CalledProcessError as error:
        return [Finding(pdf, 0, f"{error.cmd[0]} cannot read the file")]

    findings: list[Finding] = []
    pages: int = int(info.get("Pages", "0"))
    if pages < min_pages:
        findings.append(
            Finding(pdf, 0, f"{plural(pages, 'page')}, at least {min_pages} expected")
        )
    findings += [
        Finding(pdf, 0, f"no {field} in the metadata")
        for field in ("Title", "Author")
        if not info.get(field)
    ]
    findings += [
        Finding(pdf, 0, f"font {name} is not embedded")
        for name in fonts_not_embedded(fonts)
    ]
    return findings + text_findings(pdf, text, expected)


# ---------- Command line ----------


def main(argv: list[str] | None = None) -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Check the LaTeX log and the PDF of a built edition."
    )
    add_root_argument(parser)
    parser.add_argument(
        "--log", type=Path, required=True, help="LaTeX log of the build"
    )
    parser.add_argument("--pdf", type=Path, required=True, help="PDF of the build")
    parser.add_argument(
        "--min-pages", type=int, default=1, help="fewest pages accepted (default 1)"
    )
    parser.add_argument(
        "--max-overfull",
        type=float,
        default=2.0,
        metavar="PT",
        help="widest Overfull \\hbox accepted, in points (default 2.0)",
    )
    parser.add_argument(
        "--expect",
        action="append",
        default=[],
        metavar="TEXT",
        help="text that the PDF must contain; may be repeated",
    )
    args: argparse.Namespace = parser.parse_args(argv)

    for path in (args.log, args.pdf):
        if not path.is_file():
            print(f"error: {path} not found", file=sys.stderr)
            return 2
    missing: list[str] = [tool for tool in POPPLER if shutil.which(tool) is None]
    if missing:
        tools: str = ", ".join(missing)
        print(
            f"error: {tools} not found: install Poppler (brew install poppler)",
            file=sys.stderr,
        )
        return 2

    findings, others = check_log(args.log, args.max_overfull)
    findings += check_pdf(args.pdf, run_poppler, args.min_pages, args.expect)
    print_other_warnings(others)
    return report(findings, args.root, f"{args.pdf.name} and its log")


if __name__ == "__main__":
    raise SystemExit(main())
