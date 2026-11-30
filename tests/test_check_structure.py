import shutil

import pytest

import check_structure
from check_structure import check, first_difference
from texsource import Occurrence

BOTH = ["fr", "en"]


def test_the_fixture_has_two_editions_with_the_same_skeleton(tree, capsys):
    assert check(tree.root, BOTH) == []
    assert check_structure.main(["--root", str(tree.root)]) == 0
    expected = "ok: structure of fr and en (4 content files, same skeleton)\n"
    assert capsys.readouterr().out == expected


def test_one_edition_alone_is_enough(tree, capsys):
    shutil.rmtree(tree.path("en"))
    assert check_structure.main(["--root", str(tree.root)]) == 0
    assert capsys.readouterr().out == "ok: structure of fr (4 content files)\n"


def test_lang_restricts_the_check_to_one_edition(tree):
    tree.remove("en/year-1/s1/kedro.tex")
    tree.replace("en/context/introduction.tex", r"\chapter", r"\addchap")
    assert check(tree.root, ["fr"]) == []
    assert check_structure.main(["--root", str(tree.root), "--lang", "fr"]) == 0
    assert check_structure.main(["--root", str(tree.root), "--lang", "en"]) == 1


def test_an_edition_that_does_not_exist_is_a_usage_error(tree, capsys):
    shutil.rmtree(tree.path("en"))
    with pytest.raises(SystemExit) as error:
        check_structure.main(["--root", str(tree.root), "--lang", "en"])
    assert error.value.code == 2
    assert "no 'en' edition" in capsys.readouterr().err


# ---------- Files of an edition ----------


def test_a_listed_file_is_missing(tree):
    tree.remove("en/year-1/s1/kedro.tex")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/main.tex:10: src/en/year-1/s1/kedro.tex does not exist"
    ]


def test_a_file_is_listed_twice(tree):
    tree.replace(
        "main.tex", r"\end{document}", "\\reportfile{context/opening}\n\\end{document}"
    )
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/main.tex:11: context/opening is listed twice"
    ]


def test_a_file_that_main_does_not_list(tree):
    tree.write("fr/context/removed.tex", "\\chapter{Ancien chapitre}\n")
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/context/removed.tex: not listed in main.tex: "
        "add a \\reportfile or delete the file"
    ]


def test_pending_glossary_files_are_accepted(tree):
    tree.write("fr/glossary/new-y1s1.tex", "")
    assert check(tree.root, ["fr"]) == []


def test_the_files_that_main_reads_itself_must_exist(tree):
    tree.remove("fr/glossary/acronyms.tex")
    tree.remove("fr/metadata.tex")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/main.tex: src/fr/glossary/acronyms.tex does not exist",
        "src/main.tex: src/fr/metadata.tex does not exist",
    ]


# ---------- Parity ----------


def test_first_difference():
    def sequence(*items: str) -> list[Occurrence]:
        return [Occurrence(value, line) for line, value in enumerate(items, start=1)]

    assert first_difference(sequence("a", "b"), sequence("a", "b")) is None
    assert first_difference(sequence("a", "b"), sequence("a", "c")) == 1
    assert first_difference(sequence("a", "b"), sequence("a")) == 1
    assert first_difference(sequence(), sequence("a")) == 0


def test_titles_are_not_compared(tree):
    tree.replace(
        "en/year-1/s1/kedro.tex", r"\subsection{Context}", r"\subsection{Background}"
    )
    assert check(tree.root, BOTH) == []


def test_a_heading_of_another_kind(tree):
    tree.replace(
        "en/year-1/s1/kedro.tex", r"\subsection{Context}", r"\subsubsection{Context}"
    )
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/fr/year-1/s1/kedro.tex:8: heading: \\subsection here, "
        "\\subsubsection in src/en/year-1/s1/kedro.tex:8"
    ]


def test_a_starred_heading_is_another_kind(tree):
    tree.replace("en/context/introduction.tex", r"\chapter{", r"\chapter*{")
    (line,) = tree.lines(check(tree.root, BOTH))
    assert "heading: \\chapter here, \\chapter* in" in line


def test_a_heading_without_counterpart(tree):
    tree.append("fr/context/introduction.tex", "\n\\section{Plan}\n")
    tree.append("en/year-1/s1/kedro.tex", "\n\\subsection{Results}\n")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/en/year-1/s1/kedro.tex:44: heading: \\subsection has no counterpart "
        "in src/fr/year-1/s1/kedro.tex",
        "src/fr/context/introduction.tex:5: heading: \\section has no counterpart "
        "in src/en/context/introduction.tex",
    ]


def test_labels_are_the_same_in_the_same_order(tree):
    tree.replace(
        "en/year-1/s1/kedro.tex", "sec:y1s1-kedro-context", "sec:y1s1-kedro-background"
    )
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/fr/year-1/s1/kedro.tex:8: label: sec:y1s1-kedro-context here, "
        "sec:y1s1-kedro-background in src/en/year-1/s1/kedro.tex:8"
    ]


def test_the_slug_of_a_mission_is_a_label(tree):
    tree.replace("en/year-1/s1/kedro.tex", "{y1s1-kedro}", "{y1s1-kedro-pipelines}")
    (line,) = tree.lines(check(tree.root, BOTH))
    assert "label: mis:y1s1-kedro here, mis:y1s1-kedro-pipelines in" in line


def test_only_the_first_difference_of_a_kind_is_reported(tree):
    tree.replace("en/year-1/s1/kedro.tex", "fig:y1s1-pipeline}", "fig:y1s1-flow}")
    tree.replace(
        "en/year-1/s1/kedro.tex", "\\label{tab:y1s1-tools}", "\\label{tab:y1s1-list}"
    )
    lines = tree.lines(check(tree.root, BOTH))
    assert len(lines) == 1
    assert "label: fig:y1s1-pipeline here, fig:y1s1-flow in" in lines[0]


def test_figures_and_images_come_in_the_same_order(tree):
    tree.replace("en/year-1/s1/kedro.tex", "{y1s1/catalog}", "{y1s1/catalog-en}")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/fr/year-1/s1/kedro.tex:20: figure: y1s1/catalog here, "
        "y1s1/catalog-en in src/en/year-1/s1/kedro.tex:21"
    ]


def test_listings_have_the_same_language_and_label(tree):
    tree.replace("en/year-1/s1/kedro.tex", "{codeblock}{python}", "{codeblock}{sas}")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/fr/year-1/s1/kedro.tex:32: listing: python lst:y1s1-node here, "
        "sas lst:y1s1-node in src/en/year-1/s1/kedro.tex:33"
    ]


def test_citations_are_compared_as_a_set(tree):
    assert (
        check(tree.root, BOTH) == []
    )  # "kedro, pipelines" here, "pipelines, kedro" there
    tree.replace(
        "fr/year-1/s1/kedro.tex",
        r"\cite{kedro, pipelines}",
        r"\cite{flask, kedro, mlops}",
    )
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/en/year-1/s1/kedro.tex:10: citation: pipelines "
        "not cited in src/fr/year-1/s1/kedro.tex",
        "src/fr/year-1/s1/kedro.tex:10: citation: flask, mlops "
        "not cited in src/en/year-1/s1/kedro.tex",
    ]


def test_both_glossaries_define_the_same_keys(tree):
    tree.append("fr/glossary/terms.tex", "\\term{mlflow}{MLflow}{Suivi des modèles.}\n")
    tree.replace(
        "en/glossary/acronyms.tex", r"\acronym{api}{API}", r"\acronym{sdk}{SDK}"
    )
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/en/glossary/acronyms.tex:1: acronym 'sdk' is not defined in the fr glossary",
        "src/fr/glossary/acronyms.tex:1: acronym 'api' is not defined in the en glossary",
        "src/fr/glossary/terms.tex:4: term 'mlflow' is not defined in the en glossary",
    ]


def test_a_pending_glossary_file_counts_for_the_parity(tree):
    tree.append("fr/glossary/terms.tex", "\\term{mlflow}{MLflow}{Suivi des modèles.}\n")
    tree.write("en/glossary/new-y1s1.tex", "\\term{mlflow}{MLflow}{Model tracking.}\n")
    assert check(tree.root, BOTH) == []


def test_a_missing_glossary_is_reported_once(tree):
    tree.remove("en/glossary/terms.tex")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/main.tex: src/en/glossary/terms.tex does not exist"
    ]
