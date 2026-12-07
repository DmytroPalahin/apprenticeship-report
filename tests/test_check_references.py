import check_references
from check_references import check

BOTH: list[str] = ["fr", "en"]
MISSION: str = "fr/year-1/s1/kedro.tex"


def test_the_fixture_resolves_everything(tree, capsys):
    assert check(tree.root, BOTH) == []
    assert check_references.main(["--root", str(tree.root)]) == 0
    assert capsys.readouterr().out == "ok: references of fr and en (8 content files)\n"


def test_main_fails_with_one_line_per_finding(tree, capsys):
    tree.append("fr/context/introduction.tex", "Voir la~\\cref{fig:nowhere}.\n")
    assert check_references.main(["--root", str(tree.root), "--lang", "fr"]) == 1
    assert capsys.readouterr().out.splitlines() == [
        "src/fr/context/introduction.tex:4: reference to 'fig:nowhere': no such label",
        "error: 1 finding in 1 file",
    ]


# ---------- Labels and cross-references ----------


def test_a_label_is_defined_once(tree):
    tree.append(
        "fr/context/introduction.tex",
        "\\section{Plan}\\label{sec:y1s1-kedro-context}\n",
    )
    assert tree.lines(check(tree.root, ["fr"])) == [
        (
            "src/fr/year-1/s1/kedro.tex:8: label 'sec:y1s1-kedro-context' is already defined "
            "in src/fr/context/introduction.tex:4"
        )
    ]


def test_the_label_of_a_mission_and_of_a_listing_count(tree):
    tree.append(MISSION, "\\label{mis:y1s1-kedro}\\label{lst:y1s1-node}\n")
    assert tree.lines(check(tree.root, ["fr"])) == [
        (
            "src/fr/year-1/s1/kedro.tex:42: label 'mis:y1s1-kedro' is already defined "
            "in src/fr/year-1/s1/kedro.tex:1"
        ),
        (
            "src/fr/year-1/s1/kedro.tex:42: label 'lst:y1s1-node' is already defined "
            "in src/fr/year-1/s1/kedro.tex:32"
        ),
    ]


def test_a_label_starts_with_a_prefix_of_the_guide(tree):
    tree.replace(MISSION, "\\label{sec:y1s1-kedro-context}", "\\label{section:context}")
    assert tree.lines(check(tree.root, ["fr"])) == [
        (
            "src/fr/year-1/s1/kedro.tex:8: label 'section:context' has none of the prefixes "
            "part:, chap:, mis:, sec:, fig:, tab:, lst:"
        )
    ]


def test_a_reference_names_a_label_of_the_same_edition(tree):
    tree.replace(
        "en/year-1/s1/kedro.tex", "\\label{tab:y1s1-tools}", "\\label{tab:y1s1-list}"
    )
    assert check(tree.root, ["fr"]) == []
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/en/year-1/s1/kedro.tex:11: reference to 'tab:y1s1-tools': no such label"
    ]


def test_a_reference_in_a_comment_is_not_checked(tree):
    tree.append(MISSION, "% voir la \\cref{fig:later} et \\cite{later}\n")
    assert check(tree.root, ["fr"]) == []


# ---------- Bibliography ----------


def test_a_citation_names_an_entry_or_one_of_its_aliases(tree):
    tree.replace(
        MISSION, r"\cite{kedro, pipelines}", r"\cite{kedro_old, pipelines, missing}"
    )
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/year-1/s1/kedro.tex:10: citation of 'missing': no such bibliography entry"
    ]


def test_an_entry_is_cited_by_one_edition_at_least(tree):
    tree.replace(MISSION, r"\cite{kedro, pipelines}", r"\cite{kedro}")
    assert check(tree.root, BOTH) == []  # the English edition still cites it
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/common/bibliography/references.bib:9: bibliography entry 'pipelines' is never cited"
    ]


def test_every_bibliography_file_is_read(tree):
    tree.write(
        "common/bibliography/extra.bib",
        "@online{mlflow_docs,\n  title = {MLflow},\n}\n",
    )
    tree.replace(
        MISSION, r"\cite{kedro, pipelines}", r"\cite{kedro, pipelines, mlflow_docs}"
    )
    assert check(tree.root, ["fr"]) == []


def test_a_bibliography_key_is_defined_once(tree):
    entry: str = "@online{kedro_old,\n  title = {Former page},\n}\n\n@book{pipelines,\n  title = {Again},\n}\n"
    tree.write("common/bibliography/extra.bib", entry)
    tree.replace(MISSION, r"\cite{kedro, pipelines}", r"\cite{kedro_old, pipelines}")
    assert tree.lines(check(tree.root, ["fr"])) == [
        (
            "src/common/bibliography/references.bib:2: bibliography key 'kedro_old' "
            "is already defined in src/common/bibliography/extra.bib:1"
        ),
        (
            "src/common/bibliography/references.bib:9: bibliography key 'pipelines' "
            "is already defined in src/common/bibliography/extra.bib:5"
        ),
    ]


# ---------- Glossary ----------


def test_a_glossary_key_is_defined(tree):
    tree.append(MISSION, "Avec \\Gls{mlflow} et les \\glspl{api}.\n")
    tree.append(
        "fr/glossary/terms.tex", "\\term{dag}{DAG}{Graphe, voir \\gls{graphe}.}\n"
    )
    tree.append(MISSION, "Un \\gls{dag}.\n")
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/glossary/terms.tex:4: glossary key 'graphe' is not a \\term or an \\acronym",
        "src/fr/year-1/s1/kedro.tex:42: glossary key 'mlflow' is not a \\term or an \\acronym",
    ]


def test_an_entry_is_used(tree):
    tree.append(
        "fr/glossary/acronyms.tex", "\\acronym{gpu}{GPU}{Graphics Processing Unit}{}\n"
    )
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/glossary/acronyms.tex:2: acronym 'gpu' is never used"
    ]


def test_the_description_of_another_entry_is_a_use(tree):
    # in the fixture, "pipeline" is used by the description of "kedro" only
    tree.replace("fr/glossary/terms.tex", r"\glspl{pipeline}", "pipelines")
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/glossary/terms.tex:3: term 'pipeline' is never used"
    ]


def test_an_entry_does_not_use_itself(tree):
    tree.replace("fr/glossary/terms.tex", r"\glspl{pipeline}.}", "pipelines.}")
    tree.replace(
        "fr/glossary/terms.tex",
        "Suite d'étapes",
        r"Un \gls{pipeline} est une suite d'étapes",
    )
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/fr/glossary/terms.tex:3: term 'pipeline' is never used"
    ]


def test_a_glossary_key_is_defined_once(tree):
    tree.append("fr/glossary/acronyms.tex", "\\acronym{kedro}{KEDRO}{Kedro}{}\n")
    line: int = len(tree.read("fr/glossary/acronyms.tex").splitlines())
    assert tree.lines(check(tree.root, ["fr"])) == [
        (
            f"src/fr/glossary/acronyms.tex:{line}: glossary key 'kedro' is already defined "
            "in src/fr/glossary/terms.tex:2"
        )
    ]


# ---------- Diagrams and images ----------


def test_a_diagram_and_an_image_exist(tree):
    tree.replace(
        MISSION, "{common/figures/y1s1-pipeline}", "{common/figures/y1s1-flow}"
    )
    tree.replace(MISSION, "{y1s1/catalog}", "{y1s1/catalogue.png}")
    assert tree.lines(check(tree.root, ["fr"])) == [
        "src/common/figures/y1s1-pipeline.tex: diagram that no content file reads with \\input",
        "src/common/img/y1s1/catalog.png: image that no content file, diagram or logo uses",
        "src/fr/year-1/s1/kedro.tex:14: 'common/figures/y1s1-flow' does not exist",
        "src/fr/year-1/s1/kedro.tex:20: 'y1s1/catalogue.png' does not exist",
    ]


def test_an_image_may_be_named_with_its_extension(tree):
    tree.replace(MISSION, "{y1s1/catalog}", "{y1s1/catalog.png}")
    assert check(tree.root, ["fr"]) == []


def test_a_diagram_and_an_image_are_used(tree):
    tree.write(
        "common/figures/y1s1-unused.tex", "\\begin{tikzpicture}\\end{tikzpicture}\n"
    )
    tree.write("common/img/y1s1/unused.jpeg", b"jpeg")
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/common/figures/y1s1-unused.tex: diagram that no content file reads with \\input",
        "src/common/img/y1s1/unused.jpeg: image that no content file, diagram or logo uses",
    ]


def test_an_image_used_by_a_diagram_or_by_the_cover_is_used(tree):
    tree.write("common/img/y1s1/icon.pdf", b"pdf")
    tree.append("common/figures/y1s1-pipeline.tex", "\\includegraphics{y1s1/icon}\n")
    assert check(tree.root, BOTH) == []
    tree.replace(
        "common/metadata.tex", "logos/school.jpg|12mm", "logos/company.jpg|12mm"
    )
    assert tree.lines(check(tree.root, BOTH)) == [
        "src/common/img/logos/school.jpg: image that no content file, diagram or logo uses",
        "src/common/metadata.tex:4: 'logos/company.jpg' does not exist",
    ]
