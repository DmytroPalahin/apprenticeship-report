import re
from typing import TYPE_CHECKING

import pytest

import check_style
from check_style import (
    ABSTRACT_COMMANDS,
    LAYOUT_COMMANDS,
    check,
    is_internal,
    layout_findings,
    line_break_findings,
    name_patterns,
    people,
)

if TYPE_CHECKING:
    from texsource import Finding

BOTH: list[str] = ["fr", "en"]
INTRODUCTION: str = "fr/context/introduction.tex"
MISSION: str = "fr/year-1/s1/kedro.tex"


def errors(tree, languages=("fr",)) -> list[str]:
    return tree.lines(check(tree.root, list(languages))[0])


def warnings(tree, languages=("fr",)) -> list[str]:
    return tree.lines(check(tree.root, list(languages))[1])


def test_the_fixture_follows_the_rules(tree, capsys):
    assert check(tree.root, BOTH) == ([], [])
    assert check_style.main(["--root", str(tree.root)]) == 0
    assert capsys.readouterr().out == "ok: style of fr and en (8 content files)\n"


# ---------- Manual layout ----------


@pytest.mark.parametrize("command", LAYOUT_COMMANDS)
def test_a_layout_command_is_reported(tree, command):
    tree.append(INTRODUCTION, f"\nUn paragraphe.\n\\{command}\nUn autre.\n")
    assert errors(tree) == [
        f"src/fr/context/introduction.tex:6: manual layout: \\{command}"
    ]


def test_a_layout_command_with_its_arguments(tree):
    tree.append(INTRODUCTION, "\\vspace*{2mm} et \\hspace{1em}\n\\noindentation\n")
    assert errors(tree) == [
        "src/fr/context/introduction.tex:4: manual layout: \\vspace",
        "src/fr/context/introduction.tex:4: manual layout: \\hspace",
    ]


def test_the_abstract_may_set_its_keywords_apart(tree, tmp_path):
    code: str = (
        "Résumé.\n\n\\medskip\n\\noindent\\textbf{Mots-clés} : a, b.\n\\vspace{1cm}\n"
    )
    found: list[Finding] = layout_findings(
        tmp_path / "abstract.tex", code, ABSTRACT_COMMANDS
    )
    assert [(finding.line, finding.message) for finding in found] == [
        (5, "manual layout: \\vspace")
    ]

    tree.replace(
        "main.tex",
        "\\reportfile{front/ack",
        "\\reportfile{front/abstract}\n\\reportfile{front/ack",
    )
    tree.write(
        "fr/front/abstract.tex", "\\addchap{Résumé}\\label{chap:abstract}\n" + code
    )
    tree.append(INTRODUCTION, "\\medskip\n")
    assert errors(tree) == [
        "src/fr/context/introduction.tex:4: manual layout: \\medskip",
        "src/fr/front/abstract.tex:6: manual layout: \\vspace",
    ]


LINE_BREAK: str = (
    "manual layout: \\\\ ends a line of text (a blank line ends a paragraph)"
)


def test_a_line_break_that_ends_a_paragraph(tree):
    tree.append(
        INTRODUCTION, "Première ligne.\\\\\nDeuxième ligne. \\\\[2mm] Suite \\\\\n"
    )
    assert errors(tree) == [
        f"src/fr/context/introduction.tex:4: {LINE_BREAK}",
        f"src/fr/context/introduction.tex:5: {LINE_BREAK}",
    ]


@pytest.mark.parametrize(
    "legal",
    [
        "\\begin{tabular}{ll}\n a & b \\\\\n c & d \\\\\n\\end{tabular}",
        "\\begin{xltabular}{\\linewidth}{LL}\n a & b \\\\\n\\end{xltabular}",
        "\\begin{longtable}{ll}\n a & b \\\\\n\\end{longtable}",
        "\\begin{tblr}{ll}\n a & b \\\\\n\\end{tblr}",
        "$\\begin{array}{l} a \\\\ b \\end{array}$",
        "\\begin{tikzpicture}\n \\node {a\\\\b};\n\\end{tikzpicture}",
        "\\begin{minipage}{5cm}\\begin{tabular}{l} a \\\\ b \\end{tabular}\\end{minipage}",
        "\\missioncard{\n  period = {2023 \\\\ 2024},\n}",
        "\\section{Un titre\\\\sur deux lignes}",
        "\\reportpart{neutral}{Titre}{Sous-titre\\\\long}{Chapeau.}",
    ],
)
def test_a_line_break_where_it_is_not_a_paragraph_break(tmp_path, legal):
    assert line_break_findings(tmp_path / "a.tex", legal) == []


def test_a_minipage_alone_does_not_make_a_line_break_legal(tmp_path):
    code: str = "\\begin{minipage}{5cm}\n a \\\\ b\n\\end{minipage}\n\\begin{center} c \\\\ d \\end{center}"
    found: list[Finding] = line_break_findings(tmp_path / "a.tex", code)
    assert [finding.line for finding in found] == [2, 4]


def test_a_line_break_after_a_table_is_reported(tmp_path):
    code: str = "\\begin{tabular}{l} a \\\\ \\end{tabular}\nTexte.\\\\\n"
    assert [
        finding.line for finding in line_break_findings(tmp_path / "a.tex", code)
    ] == [2]


def test_a_line_that_ends_with_the_opt_out_comment_is_not_reported(tree):
    tree.append(
        INTRODUCTION,
        "Ligne.\\\\ % style: allow\n\\newpage %style:allow\n\\newpage % allow\n",
    )
    assert errors(tree) == [
        "src/fr/context/introduction.tex:6: manual layout: \\newpage"
    ]


def test_a_listing_is_not_text(tree):
    tree.replace(
        MISSION,
        "def node(rate):",
        'def node(rate):\n    print("a\\\\b")  # \\newpage XXX',
    )
    assert errors(tree) == []


# ---------- Leftovers and voice ----------


@pytest.mark.parametrize(
    "marker", ["TODO", "FIXME", "XXX", "À rédiger", "Lorem ipsum", "lorem  ipsum"]
)
def test_a_leftover_is_reported(tree, marker):
    tree.append(INTRODUCTION, f"\nSuite : {marker}.\n")
    assert errors(tree) == [f"src/fr/context/introduction.tex:5: leftover: {marker}"]


def test_a_leftover_in_a_comment_is_reported(tree):
    tree.append(INTRODUCTION, "% TODO: relire ce paragraphe\n")
    assert errors(tree) == ["src/fr/context/introduction.tex:4: leftover: TODO"]


def test_words_that_only_look_like_leftovers(tree):
    tree.append(
        INTRODUCTION,
        "Il restait un rapport à rédiger ; le masque XXXX ; la méthode TODOS.\n",
    )
    assert errors(tree) == []


def test_the_present_voice_is_a_warning_in_french_only(tree, capsys):
    tree.append(
        INTRODUCTION, "Actuellement, la migration est en cours de\nvalidation.\n"
    )
    tree.append(
        "en/context/introduction.tex", "Le mot actuellement dans une citation.\n"
    )
    assert errors(tree, BOTH) == []
    assert warnings(tree, BOTH) == [
        "src/fr/context/introduction.tex:4: present voice: Actuellement",
        "src/fr/context/introduction.tex:4: present voice: en cours de",
    ]
    assert check_style.main(["--root", str(tree.root)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "src/fr/context/introduction.tex:4: warning: present voice: Actuellement",
        "src/fr/context/introduction.tex:4: warning: present voice: en cours de",
        "ok: style of fr and en (8 content files, 2 warnings)",
    ]


def test_a_warning_can_be_allowed(tree):
    tree.append(INTRODUCTION, "Le projet est actuellement utilisé. % style: allow\n")
    assert warnings(tree) == []


# ---------- Confidentiality ----------


def test_people_are_read_from_the_acknowledgements_and_the_cover(tree):
    assert people(tree.root, BOTH) == [
        "Alan Turing",
        "Grace Hopper",
        "Jean-Paul DUPONT",
    ]
    tree.append("common/metadata.tex", "\\reportmentor{Katherine~Johnson}\n")
    tree.append(
        "en/front/acknowledgements.tex",
        "Thanks to Mrs. Hedy Lamarr and Ms Mei Li too.\n",
    )
    assert people(tree.root, BOTH) == [
        "Alan Turing",
        "Grace Hopper",
        "Hedy Lamarr",
        "Jean-Paul DUPONT",
        "Katherine Johnson",
        "Mei Li",
    ]
    assert people(tree.root, ["fr"]) == [
        "Alan Turing",
        "Grace Hopper",
        "Jean-Paul DUPONT",
        "Katherine Johnson",
    ]


def test_a_name_is_one_to_three_capitalised_words(tree):
    text: str = (
        "Merci à Monsieur Juan Garcia Lopez, à Madame Claire Martin-Dupré puis à\n"
        "Monsieur O'Brien pour son aide. Monsieur le directeur et Madame la présidente aussi ;\n"
        "enfin Madame Ada\nLovelace elle-même.\n"
    )
    tree.write("fr/front/acknowledgements.tex", text)
    tree.write("common/metadata.tex", "\\reportauthor{Ada Lovelace}\n")
    assert people(tree.root, ["fr"]) == [
        "Claire Martin-Dupré",
        "Juan Garcia Lopez",
        "O'Brien",
    ]


def test_the_author_is_not_a_name_to_hide(tree):
    tree.append("fr/front/acknowledgements.tex", "Signé : Monsieur Ada LOVELACE.\n")
    tree.append(INTRODUCTION, "Rapport d'Ada Lovelace.\n")
    assert "Ada LOVELACE" not in people(tree.root, ["fr"])
    assert errors(tree) == []


def test_a_long_family_name_is_searched_alone_and_a_short_one_with_the_first_name():
    patterns: list[re.Pattern[str]] = name_patterns(
        ["Alan Turing", "Mei Li", "Jean-Paul DUPONT", "Cher"]
    )
    assert [pattern.pattern for pattern in patterns] == [
        r"(?<!\w)DUPONT(?!\w)",
        r"(?<!\w)Mei[\s~]+Li(?!\w)",
        r"(?<!\w)Turing(?!\w)",
    ]
    assert all(pattern.flags & re.IGNORECASE for pattern in patterns)


def test_a_name_in_the_body_is_reported(tree):
    tree.append(
        INTRODUCTION,
        "Mon tuteur, M. TURING, puis Grace\nHopper et dupont.\nLa machine de Turingue.\n",
    )
    assert errors(tree) == [
        "src/fr/context/introduction.tex:4: name of a person: TURING",
        "src/fr/context/introduction.tex:5: name of a person: dupont",
        "src/fr/context/introduction.tex:5: name of a person: Hopper",
    ]


def test_a_short_family_name_needs_the_first_name(tree):
    tree.append("fr/front/acknowledgements.tex", "Merci à Madame Mei Li.\n")
    tree.append(INTRODUCTION, "Le fichier li.txt est lu.\nRelu par Mei~Li.\n")
    assert errors(tree) == [
        "src/fr/context/introduction.tex:5: name of a person: Mei Li"
    ]


def test_names_are_searched_in_comments_glossaries_and_diagrams(tree):
    tree.append(MISSION, "% relu par Alan Turing\n")
    tree.append("fr/glossary/terms.tex", "% entrée proposée par G. Hopper\n")
    tree.append("common/figures/y1s1-pipeline.tex", "\\node {Équipe de M. Dupont};\n")
    assert errors(tree) == [
        "src/common/figures/y1s1-pipeline.tex:5: name of a person: Dupont",
        "src/fr/glossary/terms.tex:4: name of a person: Hopper",
        "src/fr/year-1/s1/kedro.tex:42: name of a person: Turing",
    ]


def test_a_name_from_one_edition_is_hidden_in_the_other(tree):
    tree.append("en/front/acknowledgements.tex", "Thanks to Mr Linus Torvalds.\n")
    tree.append(INTRODUCTION, "Le noyau de Torvalds.\n")
    assert errors(tree, ["fr"]) == []
    assert errors(tree, BOTH) == [
        "src/fr/context/introduction.tex:4: name of a person: Torvalds"
    ]


def test_an_email_address_is_reported(tree):
    tree.append(
        INTRODUCTION,
        "Écrire à \\texttt{prenom.nom@socgen.com} ou à user@example.com.\n"
        "Installer vsce@2.15.0 avec \\makeatletter\\apr@id.\n",
    )
    tree.append("fr/front/acknowledgements.tex", "Contact : a.turing@univ-paris13.fr\n")
    assert errors(tree) == [
        "src/fr/context/introduction.tex:4: e-mail address: prenom.nom@socgen.com",
        "src/fr/front/acknowledgements.tex:5: e-mail address: a.turing@univ-paris13.fr",
    ]


@pytest.mark.parametrize(
    ("url", "internal"),
    [
        ("https://jupyter.intra.example.fr/hub", True),
        ("http://datalab.intranet.example.com", True),
        ("https://nas.local/share", True),
        ("https://git.corp.example.com/team/repo", True),
        ("https://www.socgen.com/tools", True),
        ("http://10.12.0.7:8888/lab", True),
        ("https://docs.kedro.org/en/stable/", False),
        ("https://www.assurances.societegenerale.com/fr/", False),
        ("http://localhost:8080/", False),
        ("https://example.com/v1.2.3.4/notes", False),
    ],
)
def test_internal_hosts(url, internal):
    assert is_internal(url) is internal


def test_an_internal_url_is_reported_even_in_a_listing(tree):
    tree.replace(MISSION, "def node(rate):", 'URL = "https://hub.intra.example.fr/api"')
    tree.append(
        INTRODUCTION,
        "Voir \\url{https://docs.kedro.org/} et \\url{http://10.0.0.1/admin}.\n",
    )
    assert errors(tree) == [
        "src/fr/context/introduction.tex:4: internal URL: http://10.0.0.1/admin",
        "src/fr/year-1/s1/kedro.tex:33: internal URL: https://hub.intra.example.fr/api",
    ]


def test_main_fails_when_a_rule_is_broken(tree, capsys):
    tree.append(INTRODUCTION, "\\newpage\nActuellement.\n")
    assert check_style.main(["--root", str(tree.root), "--lang", "fr"]) == 1
    assert capsys.readouterr().out.splitlines() == [
        "src/fr/context/introduction.tex:5: warning: present voice: Actuellement",
        "src/fr/context/introduction.tex:4: manual layout: \\newpage",
        "error: 1 finding in 1 file",
    ]
