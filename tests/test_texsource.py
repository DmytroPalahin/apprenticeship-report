from pathlib import Path
import shutil

import pytest

from texsource import (
    Command,
    Finding,
    Occurrence,
    SourceError,
    blank_verbatim,
    citations,
    content_files,
    display_path,
    editions,
    environment_spans,
    find_all,
    find_commands,
    find_environments,
    format_finding,
    glossary_entries,
    glossary_files,
    glossary_uses,
    graphics,
    image_files,
    labels,
    line_of,
    logos,
    ordered,
    parse_bib,
    plural,
    references,
    report,
    report_paths,
    resolve_figure,
    resolve_image,
    strip_comments,
    structure,
    tex_code,
)


def values(found: list[Occurrence]) -> list[str]:
    return [item.value for item in found]


# ---------- Comments and listings ----------


def test_a_comment_runs_to_the_end_of_its_line():
    text: str = "one % two\n% three\nfour"
    assert strip_comments(text) == "one \n\nfour"


def test_an_escaped_percent_sign_is_not_a_comment():
    assert strip_comments(r"80\,\% of the rows % really") == r"80\,\% of the rows "
    assert strip_comments(r"a \% b \% c") == r"a \% b \% c"


def test_a_percent_sign_after_a_line_break_is_a_comment():
    assert strip_comments(r"first row \\% note") == r"first row \\"
    assert strip_comments(r"\\\% kept") == r"\\\% kept"


def test_every_line_keeps_its_number():
    text: str = "a % x\n% y\n\nb % z\n"
    assert strip_comments(text).count("\n") == text.count("\n")
    assert line_of(strip_comments(text), strip_comments(text).index("b")) == 4


LISTING: str = r"""Before % comment
\begin{codeblock}{sas}{A macro.}{lst:macro}
%macro load(table);  /* 100% SAS */
%mend;
\end{codeblock} % after
% \begin{codeblock}{python}{Commented out.}{lst:none}
After \label{sec:after}"""


def test_a_percent_sign_in_a_listing_is_not_a_comment():
    lines: list[str] = strip_comments(LISTING).split("\n")
    assert lines[0] == "Before "
    assert lines[2] == "%macro load(table);  /* 100% SAS */"
    assert lines[4] == r"\end{codeblock} "
    assert lines[5] == ""  # a listing that is commented out does not start
    assert lines[6] == r"After \label{sec:after}"


def test_the_code_has_no_comment_and_no_listing_body():
    lines: list[str] = tex_code(LISTING).split("\n")
    assert lines[1] == r"\begin{codeblock}{sas}{A macro.}{lst:macro}"
    assert lines[2:4] == ["", ""]
    assert lines[6] == r"After \label{sec:after}"
    assert len(lines) == len(LISTING.split("\n"))


def test_blank_verbatim_keeps_the_comments():
    lines: list[str] = blank_verbatim(LISTING).split("\n")
    assert lines[0] == "Before % comment"
    assert lines[2:4] == ["", ""]
    assert lines[5].startswith("% \\begin{codeblock}")


def test_a_listing_on_one_line_does_not_swallow_the_rest():
    text: str = "\\begin{verbatim}a % b\\end{verbatim}\nnext % comment"
    assert tex_code(text).split("\n")[1] == "next "


# ---------- Commands ----------


def test_a_command_and_its_argument():
    (command,) = find_commands(r"See \label{sec:intro}.", "label")
    assert command.arguments == ("sec:intro",)
    assert (command.name, command.starred, command.options) == ("label", False, ())
    assert (command.start, command.end, command.line) == (4, 21, 1)


def test_nested_braces_belong_to_the_argument():
    (command,) = find_commands(
        r"\chapter{Le {\itshape Data} Lab {a{b}c}} suite", "chapter"
    )
    assert command.arguments == (r"Le {\itshape Data} Lab {a{b}c}",)


def test_escaped_braces_do_not_nest():
    (command,) = find_commands(r"\code{d = \{\}} and \code{\}}", "code")[:1]
    assert command.arguments == (r"d = \{\}",)
    assert len(find_commands(r"\code{d = \{\}} and \code{\}}", "code")) == 2


def test_optional_arguments():
    (label,) = find_commands(r"\label[mission]{mis:kedro}", "label")
    assert (label.options, label.arguments) == (("mission",), ("mis:kedro",))
    (mission,) = find_commands(r"\mission[Court]{Titre long}{y1s1-kedro}", "mission", 2)
    assert (mission.options, mission.arguments) == (
        ("Court",),
        ("Titre long", "y1s1-kedro"),
    )
    (image,) = find_commands(
        r"\includegraphics[width=.8\linewidth]{y1s1/plot}", "includegraphics"
    )
    assert image.arguments == ("y1s1/plot",)


def test_a_bracket_inside_braces_does_not_close_an_optional_argument():
    (term,) = find_commands(r"\term[sort={a]b}]{key}{Name}{Text.}", "term", 3)
    assert term.options == ("sort={a]b}",)
    assert term.arguments == ("key", "Name", "Text.")


def test_a_bracket_after_the_last_argument_is_text():
    (command,) = find_commands(r"\gls{kedro} [sic]", "gls")
    assert command.options == ()
    assert command.end == len(r"\gls{kedro}")


def test_arguments_on_several_lines():
    text: str = "\\reportpart{neutral}{Contexte}\n  {Sous-titre}\n  {Un chapeau\nsur deux lignes.}\n"
    (part,) = find_commands(text, "reportpart", 4)
    assert part.arguments == (
        "neutral",
        "Contexte",
        "Sous-titre",
        "Un chapeau\nsur deux lignes.",
    )
    assert part.line == 1


def test_a_blank_line_ends_the_search_for_an_argument():
    assert find_commands("\\mission{Titre}\n\n{y1s1-kedro}", "mission", 2) == []


def test_an_argument_may_contain_other_commands():
    text: str = (
        r"\caption{Voir la~\cref{fig:a} et \textbf{le \gls{kedro}}.}\label{fig:b}"
    )
    (caption,) = find_commands(text, "caption")
    assert caption.arguments == (r"Voir la~\cref{fig:a} et \textbf{le \gls{kedro}}.",)
    assert values(references(text)) == ["fig:a"]
    assert values(glossary_uses(text)) == ["kedro"]
    assert values(labels(text)) == ["fig:b"]


def test_a_name_is_matched_whole():
    text: str = r"\gls{a} \glspl{b} \glslink{c}{text} \Gls{d}"
    assert [command.arguments[0] for command in find_commands(text, "gls")] == ["a"]
    assert find_commands(r"\labelsep{x}", "label") == []


def test_a_starred_command():
    (section,) = find_commands(r"\section*{Sans numéro}", "section")
    assert section.starred
    assert section.arguments == ("Sans numéro",)


def test_a_command_without_its_argument_is_ignored():
    assert find_commands(r"\label", "label") == []
    assert find_commands(r"\label text", "label") == []
    assert find_commands(r"\mission{Titre}", "mission", 2) == []
    assert find_commands(r"\label{never closed", "label") == []


def test_a_line_break_before_a_word_is_not_a_command():
    assert find_commands(r"a \\label{x}", "label") == []
    assert len(find_commands(r"a \\\label{x}", "label")) == 1


def test_a_command_without_argument():
    (command,) = find_commands("a\n\\newpage\nb", "newpage", 0)
    assert command.line == 2
    assert find_commands(r"\newpagestyle", "newpage", 0) == []


def test_line_numbers_of_commands():
    text: str = "\n\n\\label{a}\ntext \\label{b}\n"
    assert [command.line for command in find_commands(text, "label")] == [3, 4]


def test_an_environment_and_its_arguments():
    text: str = "\\begin{codeblock}[numbers=none]{python}{Un {nœud}.}{lst:node}\ncode\n\\end{codeblock}"
    (block,) = find_environments(text, "codeblock", 3)
    assert block.options == ("numbers=none",)
    assert block.arguments == ("python", "Un {nœud}.", "lst:node")
    assert len(find_environments("\\begin{figure*}[t]\\end{figure*}", "figure")) == 1
    assert find_environments(r"\begin{tabularx}{\linewidth}{LL}", "tabular") == []


def test_find_all_follows_the_order_of_the_text():
    text: str = r"\section{A}\chapter{B}\subsection{C}\section*{D}"
    found: list[Command] = find_all(text, {"chapter": 1, "section": 1, "subsection": 1})
    assert [command.name for command in found] == [
        "section",
        "chapter",
        "subsection",
        "section",
    ]
    assert [command.name for command in structure(text)] == [
        "section",
        "chapter",
        "subsection",
        "section",
    ]


def test_environment_spans():
    text: str = (
        r"a \begin{tabular}{l} b \begin{tabular}{l} c \end{tabular} d \end{tabular} e"
    )
    assert environment_spans(text, "tabular") == [(2, len(text) - 2)]
    assert environment_spans(r"\begin{tabularx}{l}\end{tabularx}", "tabular") == []
    open_ended: str = r"x \begin{tikzpicture} y"
    assert environment_spans(open_ended, "tikzpicture") == [(2, len(open_ended))]


# ---------- What a text defines and uses ----------


def test_labels_come_from_three_commands():
    text: str = (
        "\\mission[Court]{Kedro}{y1s1-kedro}\n"
        "\\label{sec:a}\\label[mission]{mis:other}\n"
        "\\begin{codeblock}{python}{Légende}{lst:node}\n"
        "\\label{lst:ignored}\n"
        "\\end{codeblock}\n"
        "\\begin{codeblock}{text}{Sans label}{}\n"
        "\\end{codeblock}\n"
    )
    assert labels(tex_code(text)) == [
        Occurrence("mis:y1s1-kedro", 1),
        Occurrence("sec:a", 2),
        Occurrence("mis:other", 2),
        Occurrence("lst:node", 3),
    ]


def test_references_and_citations_split_their_lists():
    text: str = "\\cref{fig:a, tab:b}\n\\Cref{mis:c} \\ref{chap:d} \\pageref{sec:e}\n\\cite[p.~3]{one,two}"
    assert references(text) == [
        Occurrence("fig:a", 1),
        Occurrence("tab:b", 1),
        Occurrence("mis:c", 2),
        Occurrence("chap:d", 2),
        Occurrence("sec:e", 2),
    ]
    assert citations(text) == [Occurrence("one", 3), Occurrence("two", 3)]


def test_glossary_uses():
    text: str = (
        r"\gls{a} \glspl{b} \Gls{c} \Glspl{d} \glslink{e}{texte} \glsentryname{f}"
    )
    text += r" \Glslink{g}{Texte} \GLS{h} \glsdisp{i}{texte}"
    assert values(glossary_uses(text)) == ["a", "b", "c", "d", "e", "g", "h", "i"]


def test_graphics_are_diagrams_and_images():
    text: str = (
        "\\input{common/figures/y1s1-pipeline}\n"
        "\\input{common/metadata}\n"
        "\\screenshot[width=.8\\linewidth]{y1s1/catalog}\n"
        "\\includegraphics{y1s1/plot.png}\n"
    )
    assert graphics(text) == [
        Occurrence("common/figures/y1s1-pipeline", 1),
        Occurrence("y1s1/catalog", 3),
        Occurrence("y1s1/plot.png", 4),
    ]


def test_logos_of_the_cover():
    text: str = "\\reportlogos{\n  logos/a.jpg|12mm,\n  logos/b.jpg|6.5mm,\n}"
    assert values(logos(text)) == ["logos/a.jpg", "logos/b.jpg"]


def test_glossary_entries():
    text: str = (
        "\\term{kedro}{Kedro}{Framework de \\glspl{pipeline}.}\n"
        "\\acronym[sort=gpu]{gpu}{GPU}{Graphics Processing Unit}{Processeur\n graphique.}\n"
    )
    term, acronym = glossary_entries(text)
    assert (term.kind, term.key, term.line) == ("term", "kedro", 1)
    assert values(glossary_uses(term.text)) == ["pipeline"]
    assert (acronym.kind, acronym.key, acronym.line) == ("acronym", "gpu", 2)
    assert "Graphics Processing Unit" in acronym.text


# ---------- Bibliography ----------

BIB: str = r"""% a comment that names @online{not_an_entry, and `ids`
@string{pub = "Springer"}

@online{code_server_docs,
  author  = {{Coder}},
  title   = {code-server {D}ocumentation},
  url     = {https://example.org/a%20b},
  urldate = {2024-01-28},
  ids     = {code_server, vscode_web},
}

@Book{data_matching,
  author    = "Christen, Peter",
  publisher = pub,
  year      = 2012
}
"""


def test_entries_of_a_bib_file():
    online, book = parse_bib(BIB)
    assert (online.kind, online.key, online.line) == ("online", "code_server_docs", 4)
    assert (book.kind, book.key, book.line) == ("book", "data_matching", 12)


def test_aliases_of_an_entry():
    online, book = parse_bib(BIB)
    assert online.aliases == ["code_server", "vscode_web"]
    assert online.names == ["code_server_docs", "code_server", "vscode_web"]
    assert book.aliases == []


def test_fields_of_an_entry():
    online, book = parse_bib(BIB)
    assert online.fields["title"].value == "code-server {D}ocumentation"
    assert online.fields["author"].value == "{Coder}"
    assert (online.fields["url"].value, online.fields["url"].line) == (
        "https://example.org/a%20b",
        7,
    )
    assert book.fields["author"].value == "Christen, Peter"
    assert book.fields["publisher"].value == "pub"
    assert book.fields["year"].value == "2012"


def test_an_entry_that_never_closes_is_still_read():
    (entry,) = parse_bib("@misc{open,\n  title = {Never closed")
    assert entry.key == "open"
    assert entry.fields["title"].value == "Never closed"


# ---------- Files of the repository ----------


def test_report_paths_are_read_from_main(tree):
    assert report_paths(tree.root) == [
        Occurrence("front/acknowledgements", 6),
        Occurrence("context/opening", 7),
        Occurrence("context/introduction", 8),
        Occurrence("year-1/s1/kedro", 10),
    ]


def test_content_files_are_those_that_exist(tree):
    tree.remove("en/context/opening.tex")
    names: list[str] = [
        path.relative_to(tree.path("en")).as_posix()
        for path in content_files(tree.root, "en")
    ]
    assert names == [
        "front/acknowledgements.tex",
        "context/introduction.tex",
        "year-1/s1/kedro.tex",
    ]


def test_glossary_files_are_the_terms_and_the_acronyms(tree):
    tree.write("fr/glossary/notes.tex", "")
    names: list[str] = [path.name for path in glossary_files(tree.root, "fr")]
    assert names == ["terms.tex", "acronyms.tex"]


def test_editions_are_the_folders_that_exist(tree):
    assert editions(tree.root) == ["fr", "en"]
    assert editions(tree.root, ["en", "fr", "en"]) == ["fr", "en"]
    assert editions(tree.root, ["en"]) == ["en"]


def test_a_missing_edition_is_an_error_only_when_it_is_requested(tree):
    shutil.rmtree(tree.path("en"))
    assert editions(tree.root) == ["fr"]
    with pytest.raises(SourceError, match="no 'en' edition"):
        editions(tree.root, ["en"])


def test_a_folder_without_report_is_an_error(tmp_path):
    with pytest.raises(SourceError, match=r"main\.tex not found"):
        editions(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.tex").write_text("")
    with pytest.raises(SourceError, match="no edition"):
        editions(tmp_path)


def test_images_are_found_with_or_without_extension(tree):
    catalog: Path = tree.path("common/img/y1s1/catalog.png")
    assert resolve_image(tree.root, "y1s1/catalog") == catalog
    assert resolve_image(tree.root, "y1s1/catalog.png") == catalog
    assert resolve_image(tree.root, "common/img/y1s1/catalog") == catalog
    assert resolve_image(tree.root, "y1s1/missing") is None
    assert resolve_image(tree.root, "y1s1") is None  # a folder is not an image


def test_image_files_are_the_images_only(tree):
    tree.write("common/img/y1s1/.DS_Store", b"")
    tree.write("common/img/y1s1/PLOT.PDF", b"pdf")
    names: list[str] = [path.name for path in image_files(tree.root)]
    assert names == ["school.jpg", "PLOT.PDF", "catalog.png"]


def test_a_diagram_is_a_tex_file(tree):
    expected: Path = tree.path("common/figures/y1s1-pipeline.tex")
    assert resolve_figure(tree.root, "common/figures/y1s1-pipeline") == expected
    assert resolve_figure(tree.root, "common/figures/y1s1-pipeline.tex") == expected


# ---------- Findings ----------


def test_a_finding_is_printed_relative_to_the_root(tmp_path):
    file: Path = tmp_path / "src" / "fr" / "a.tex"
    assert (
        format_finding(Finding(file, 42, "message"), tmp_path)
        == "src/fr/a.tex:42: message"
    )
    assert (
        format_finding(Finding(file, 0, "whole file"), tmp_path)
        == "src/fr/a.tex: whole file"
    )


def test_a_file_outside_the_root_keeps_its_path(tmp_path):
    outside: Path = Path("/elsewhere/build/report.log")
    assert display_path(outside, tmp_path) == "/elsewhere/build/report.log"


def test_findings_are_ordered_by_file_and_line(tmp_path):
    a, b = tmp_path / "a.tex", tmp_path / "b.tex"
    findings: list[Finding] = [
        Finding(b, 1, "x"),
        Finding(a, 7, "second of the line"),
        Finding(a, 7, "first of the line"),
        Finding(a, 2, "y"),
        Finding(b, 1, "x"),
    ]
    assert ordered(findings) == [
        Finding(a, 2, "y"),
        Finding(a, 7, "second of the line"),
        Finding(a, 7, "first of the line"),
        Finding(b, 1, "x"),
    ]


def test_report_prints_the_findings_and_fails(tmp_path, capsys):
    findings: list[Finding] = [
        Finding(tmp_path / "b.tex", 3, "two"),
        Finding(tmp_path / "a.tex", 1, "one"),
    ]
    assert report(findings, tmp_path, "nothing") == 1
    assert capsys.readouterr().out.splitlines() == [
        "a.tex:1: one",
        "b.tex:3: two",
        "error: 2 findings in 2 files",
    ]


def test_report_is_quiet_when_everything_passes(tmp_path, capsys):
    assert report([], tmp_path, "structure of fr") == 0
    assert capsys.readouterr().out == "ok: structure of fr\n"


def test_plural():
    assert plural(0, "file") == "0 files"
    assert plural(1, "file") == "1 file"
    assert plural(2, "file") == "2 files"
