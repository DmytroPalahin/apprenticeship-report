from pathlib import Path
import shutil
import subprocess
from typing import TYPE_CHECKING

import pytest

import check_build
from check_build import (
    check_log,
    check_pdf,
    fonts_not_embedded,
    log_lines,
    parse_pdfinfo,
    text_findings,
)

if TYPE_CHECKING:
    from texsource import Finding

LOG: str = """This is LuaHBTeX, Version 1.24.0 (TeX Live 2026)
LaTeX Font Warning: Font shape `OML/cmm/m/it' in size <12.5> not available
(Font)              size <12> substituted on input line 1.

LaTeX Warning: Reference `chap:timeline' on page 7 undefined on input line 9.

LaTeX Warning: Reference `mis:y3s1-callbot-evaluation' on page 1 undefined on i
nput line 65.

LaTeX Warning: Citation 'kedro_docs' on page 3 undefined on input line 12.

LaTeX Warning: Label `fig:twice' multiply defined.

Missing character: There is no → (U+2192) in font [SourceSerif4-Regular]:+tlig;!
Overfull \\hbox (12.5pt too wide) in paragraph at lines 10--12
Overfull \\hbox (1.2pt too wide) in paragraph at lines 20--21
Overfull \\hbox (2.0pt too wide) detected at line 30
Underfull \\hbox (badness 10000) in paragraph at lines 40--41
Overfull \\vbox (3.0pt too high) has occurred while \\output is active
Package tracklang Warning: No `datatool' support for dialect `french'  on input
 line 55.
Class scrreprt Warning: something about the layout.
LaTeX Font Warning: Size substitutions with differences
LaTeX Warning: There were undefined references.
LaTeX Warning: There were multiply-defined labels.
"""

PDFINFO: str = """Title:           Rapport d'alternance \u2013 2023 \u2013 2026
Author:          Ada Lovelace
Creator:         LaTeX with hyperref
CreationDate:    Mon Nov 30 03:29:10 2026 CET
Pages:           21
Page size:       595.276 x 841.89 pts (A4)
"""

PDFFONTS: str = """name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
IWGGKB+Inter-ExtraBold               CID Type 0C       Identity-H       yes yes yes     48  0
XXFZMH+SourceSerif4-Regular          CID Type 0C (OT)  Identity-H       yes yes yes     51  0
Helvetica                            Type 1            WinAnsi          no  no  no      60  0
"""

TEXT: str = "Rapport d'alternance\nAda Lovelace\n\fChapitre 1\nLa mission est décrite\ndans la figure 4.2.\n\f"


def poppler(
    info: str = PDFINFO,
    fonts: str = PDFFONTS.split("Helvetica", maxsplit=1)[0],
    text: str = TEXT,
):
    """A stand-in for Poppler: answers each tool with a prepared output."""
    outputs: dict[str, str] = {"pdfinfo": info, "pdffonts": fonts, "pdftotext": text}

    def run(command: list[str]) -> str:
        return outputs[command[0]]

    return run


def messages(findings) -> list[tuple[int, str]]:
    return [(finding.line, finding.message) for finding in findings]


# ---------- The log ----------


def test_a_message_cut_by_tex_is_joined():
    cut: str = "LaTeX Warning: Reference `mis:y3s1-callbot-evaluation' on page 1 undefined on i"
    assert len(cut) == 79
    log: bytes = f"first\n{cut}\nnput line 65.\n\nlast".encode()
    assert log_lines(log) == [
        (1, "first"),
        (2, cut + "nput line 65."),
        (4, ""),
        (5, "last"),
    ]


def test_a_cut_inside_a_character_is_repaired():
    # 80 bytes: TeX cuts after the first byte of "é"
    line: bytes = ("x" * 78 + "é").encode()
    log: bytes = line[:79] + b"\n" + line[79:] + b" end\n"
    assert log_lines(log) == [(1, "x" * 78 + "é end")]


def test_what_fails_in_a_log(tmp_path):
    log: Path = tmp_path / "report.log"
    log.write_text(LOG, encoding="utf-8")
    findings, _ = check_log(log, max_overfull=2.0)
    assert {finding.file for finding in findings} == {log}
    assert messages(findings) == [
        (5, "undefined reference 'chap:timeline' (page 7)"),
        (7, "undefined reference 'mis:y3s1-callbot-evaluation' (page 1)"),
        (10, "undefined citation 'kedro_docs' (page 3)"),
        (12, "label 'fig:twice' is defined several times"),
        (
            14,
            "missing character: There is no → (U+2192) in font [SourceSerif4-Regular]:+tlig;!",
        ),
        (15, "Overfull \\hbox, 12.5pt too wide in paragraph at lines 10--12"),
    ]


def test_the_other_warnings_are_counted_by_type(tmp_path):
    log: Path = tmp_path / "report.log"
    log.write_text(LOG, encoding="utf-8")
    _, others = check_log(log, max_overfull=2.0)
    assert dict(others) == {
        "LaTeX Font Warning": 2,
        "Overfull \\hbox, at most 2pt": 2,
        "Overfull \\vbox": 1,
        "Package tracklang Warning": 1,
        "Class scrreprt Warning": 1,
    }


def test_the_overfull_limit_is_an_option(tmp_path):
    log: Path = tmp_path / "report.log"
    log.write_text(LOG, encoding="utf-8")
    strict, _ = check_log(log, max_overfull=0)
    assert sum("Overfull" in finding.message for finding in strict) == 3
    loose, others = check_log(log, max_overfull=20)
    assert not any("Overfull" in finding.message for finding in loose)
    assert others["Overfull \\hbox, at most 20pt"] == 3


def test_a_clean_log(tmp_path):
    log: Path = tmp_path / "report.log"
    log.write_text("This is LuaHBTeX\nOutput written on report.pdf (21 pages).\n")
    assert check_log(log, max_overfull=2.0) == ([], {})


# ---------- The PDF ----------


def test_pdfinfo_fields():
    info: dict[str, str] = parse_pdfinfo(PDFINFO)
    assert info["Title"] == "Rapport d'alternance \u2013 2023 \u2013 2026"
    assert info["Pages"] == "21"
    assert info["CreationDate"] == "Mon Nov 30 03:29:10 2026 CET"


def test_fonts_that_are_not_embedded():
    assert fonts_not_embedded(PDFFONTS) == ["Helvetica"]
    assert fonts_not_embedded(PDFFONTS.split("Helvetica", maxsplit=1)[0]) == []
    assert fonts_not_embedded("") == []


def test_a_good_pdf(tmp_path):
    expected: list[str] = [
        "Rapport d'alternance",
        "Ada Lovelace",
        "est décrite dans la figure",
    ]
    assert check_pdf(tmp_path / "report.pdf", poppler(), 20, expected) == []


def test_too_few_pages(tmp_path):
    findings: list[Finding] = check_pdf(tmp_path / "report.pdf", poppler(), 80, [])
    assert messages(findings) == [(0, "21 pages, at least 80 expected")]


def test_metadata_must_be_set(tmp_path):
    info: str = "Title:           \nCreator:         LaTeX\nPages:           21\n"
    findings: list[Finding] = check_pdf(
        tmp_path / "report.pdf", poppler(info=info), 1, []
    )
    assert messages(findings) == [
        (0, "no Title in the metadata"),
        (0, "no Author in the metadata"),
    ]


def test_every_font_must_be_embedded(tmp_path):
    findings: list[Finding] = check_pdf(
        tmp_path / "report.pdf", poppler(fonts=PDFFONTS), 1, []
    )
    assert messages(findings) == [(0, "font Helvetica is not embedded")]


def test_text_must_be_extractable(tmp_path):
    pdf: Path = tmp_path / "report.pdf"
    assert messages(text_findings(pdf, "\n \f\n\f", ["Rapport"])) == [
        (0, "no text can be extracted")
    ]


def test_expected_text_and_unresolved_references(tmp_path):
    text: str = (
        "Rapport\nd\u2019alternance\n\fVoir la figure ??.\n\fPage 3\n\fAnnexe ??\n\f"
    )
    findings: list[Finding] = text_findings(
        tmp_path / "report.pdf", text, ["Rapport d'alternance", "Synthèse"]
    )
    assert messages(findings) == [
        (0, "expected text not found: Synthèse"),
        (0, "page 2: '??' left by an unresolved reference"),
        (0, "page 4: '??' left by an unresolved reference"),
    ]


def test_a_file_that_poppler_cannot_read(tmp_path):
    def run(command: list[str]) -> str:
        raise subprocess.CalledProcessError(1, command)

    findings: list[Finding] = check_pdf(tmp_path / "report.pdf", run, 1, [])
    assert messages(findings) == [(0, "pdfinfo cannot read the file")]


# ---------- Command line ----------


@pytest.fixture
def build(tmp_path, monkeypatch) -> tuple[Path, Path]:
    """A clean log and a PDF read by the stand-in for Poppler."""
    log, pdf = tmp_path / "report.log", tmp_path / "report.pdf"
    log.write_text("Output written on report.pdf (21 pages).\n")
    pdf.write_bytes(b"%PDF-1.5")
    monkeypatch.setattr(check_build, "run_poppler", poppler())
    monkeypatch.setattr(check_build.shutil, "which", lambda tool: f"/usr/bin/{tool}")
    return log, pdf


def test_main_passes_on_a_good_build(build, tmp_path, capsys):
    log, pdf = build
    arguments: list[str] = [
        "--root",
        str(tmp_path),
        "--log",
        str(log),
        "--pdf",
        str(pdf),
    ]
    assert (
        check_build.main([*arguments, "--min-pages", "21", "--expect", "Ada Lovelace"])
        == 0
    )
    assert capsys.readouterr().out == "ok: report.pdf and its log\n"


def test_main_prints_the_findings_and_the_other_warnings(build, tmp_path, capsys):
    log, pdf = build
    log.write_text(LOG, encoding="utf-8")
    arguments: list[str] = [
        "--root",
        str(tmp_path),
        "--log",
        str(log),
        "--pdf",
        str(pdf),
    ]
    assert (
        check_build.main([*arguments, "--max-overfull", "20", "--expect", "Synthèse"])
        == 1
    )
    assert capsys.readouterr().out.splitlines() == [
        "other warnings of the log (they do not fail the check):",
        "     3  Overfull \\hbox, at most 20pt",
        "     2  LaTeX Font Warning",
        "     1  Class scrreprt Warning",
        "     1  Overfull \\vbox",
        "     1  Package tracklang Warning",
        "report.log:5: undefined reference 'chap:timeline' (page 7)",
        "report.log:7: undefined reference 'mis:y3s1-callbot-evaluation' (page 1)",
        "report.log:10: undefined citation 'kedro_docs' (page 3)",
        "report.log:12: label 'fig:twice' is defined several times",
        (
            "report.log:14: missing character: There is no → (U+2192) in font "
            "[SourceSerif4-Regular]:+tlig;!"
        ),
        "report.pdf: expected text not found: Synthèse",
        "error: 6 findings in 2 files",
    ]


def test_main_needs_both_files(build, capsys):
    log, pdf = build
    assert (
        check_build.main(["--log", str(log), "--pdf", str(pdf.with_name("other.pdf"))])
        == 2
    )
    assert "other.pdf not found" in capsys.readouterr().err
    with pytest.raises(SystemExit) as error:
        check_build.main(["--log", str(log)])
    assert error.value.code == 2


def test_main_needs_poppler(build, monkeypatch, capsys):
    log, pdf = build
    monkeypatch.setattr(check_build.shutil, "which", lambda _tool: None)
    assert check_build.main(["--log", str(log), "--pdf", str(pdf)]) == 2
    assert "install Poppler" in capsys.readouterr().err


# ---------- With the real Poppler ----------


def minimal_pdf(text: str) -> bytes:
    """A one-page PDF with a title, an author and a font that is not embedded."""
    stream: bytes = f"BT /F1 12 Tf 20 100 Td ({text}) Tj ET".encode()
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 200] /Contents 4 0 R"
            b" /Resources << /Font << /F1 5 0 R >> >> >>"
        ),
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Title (Report) /Author (Ada Lovelace) >>",
    ]
    pdf: bytes = b"%PDF-1.4\n"
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    xref: int = len(pdf)
    pdf += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    pdf += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    pdf += b"trailer\n<< /Size %d /Root 1 0 R /Info 6 0 R >>\n" % (len(objects) + 1)
    return pdf + b"startxref\n%d\n%%%%EOF\n" % xref


@pytest.mark.skipif(
    any(shutil.which(tool) is None for tool in check_build.POPPLER),
    reason="Poppler (pdfinfo, pdffonts, pdftotext) is not installed",
)
def test_a_real_pdf_read_by_poppler(tmp_path, capsys):
    log, pdf = tmp_path / "report.log", tmp_path / "report.pdf"
    log.write_text("Output written on report.pdf (1 page).\n")
    pdf.write_bytes(minimal_pdf("See figure ?? of the report"))
    arguments: list[str] = [
        "--root",
        str(tmp_path),
        "--log",
        str(log),
        "--pdf",
        str(pdf),
    ]
    assert (
        check_build.main([*arguments, "--min-pages", "2", "--expect", "of the report"])
        == 1
    )
    assert capsys.readouterr().out.splitlines() == [
        "report.pdf: 1 page, at least 2 expected",
        "report.pdf: font Helvetica is not embedded",
        "report.pdf: page 1: '??' left by an unresolved reference",
        "error: 3 findings in 1 file",
    ]
