import report_stats
from report_stats import (
    Counts,
    Part,
    count,
    count_words,
    format_markdown,
    format_text,
    outline,
    plain_text,
)
from texsource import content_files, read_tex


def test_a_command_gives_way_to_its_arguments():
    assert plain_text(
        r"Un \textbf{mot} en \emph{gras} et \code{pl.scan\_parquet}."
    ) == ("Un mot en gras et pl.scan_parquet.")
    assert (
        plain_text(r"80\,\% des 1\,500 lignes, soit 12~Go \& plus")
        == "80% des 1500 lignes, soit 12 Go plus"
    )


def test_arguments_that_are_not_text_are_dropped():
    text: str = (
        r"Voir la~\cref{fig:a,tab:b} \cite[p.~3]{kedro_docs}\label{sec:x} et "
        r"\link{https://example.org/a}{ce lien}, \url{https://example.org/b}, "
        r"\textcolor{apryearone}{\rule[-.2ex]{.9em}{.9em}}~la première."
    )
    assert plain_text(text) == "Voir la et ce lien, , la première."


def test_a_glossary_term_is_one_word():
    assert (
        count_words(
            r"\Gls{jupyterhub} répartit les \glspl{worker} et \glslink{gpu}{les cartes}."
        )
        == 7
    )


def test_headings_keep_their_titles_only():
    assert (
        plain_text(r"\mission[Court]{Kedro et MLflow}{y1s1-kedro}") == "Kedro et MLflow"
    )
    assert plain_text(
        r"\reportpart{yearone}{Première année}{2023--2024}{Le chapeau.}"
    ) == ("Première année 2023--2024 Le chapeau.")


def test_markup_of_environments_is_dropped():
    code: str = (
        "\\begin{table}[htbp]\n"
        "  \\caption{Les outils.}\\label{tab:tools}\n"
        "  \\begin{tabularx}{\\linewidth}{@{}P{30mm}LL@{}}\n"
        "    \\toprule\n"
        "    \\hd{Outil} & \\hd{Rôle} \\\\\n"
        "    Kedro & pipelines \\\\\n"
        "  \\end{tabularx}\n"
        "\\end{table}\n"
        "\\begin{codeblock}{python}{Un nœud.}{lst:node}\n"
        "\n"
        "\\end{codeblock}\n"
    )
    assert plain_text(code) == "Les outils. Outil Rôle Kedro pipelines Un nœud."


def test_the_keys_of_a_mission_card_are_not_words():
    card: str = "\\missioncard{\n  period = {Juin -- août 2024},\n  stack  = {Python, Kedro},\n}"
    assert plain_text(card) == "Juin -- août 2024, Python, Kedro,"
    assert count_words(card) == 5


def test_a_word_has_a_letter_or_a_digit():
    assert count_words("Trois mots : oui ; -- « 2024 » !") == 4
    assert count_words("l'entreprise d'accueil") == 2
    assert count_words("") == 0


def test_counts_of_a_piece_of_code(tree):
    counts: Counts = count(read_tex(tree.path("fr/year-1/s1/kedro.tex")))
    assert counts == Counts(
        missions=1, figures=2, tables=1, listings=1, glossary=2, citations=2, words=44
    )


def test_counts_add_up():
    assert Counts(1, 2, 3, 4, 5, 6, 7) + Counts(words=3, missions=1) == Counts(
        2, 2, 3, 4, 5, 6, 10
    )


def test_outline_of_the_fixture(tree):
    parts: list[Part] = outline(
        read_tex(path) for path in content_files(tree.root, "fr")
    )
    assert [
        (part.title, [chapter.title for chapter in part.chapters]) for part in parts
    ] == [
        ("Front matter", ["Remerciements"]),
        ("Contexte", ["Introduction"]),
    ]
    front, context = parts
    assert front.counts == Counts(words=15)
    assert context.opening == Counts(words=9)
    assert context.chapters[0].counts == Counts(
        missions=1, figures=2, tables=1, listings=1, glossary=2, citations=2, words=51
    )
    assert context.counts.words == 60


def test_what_follows_a_chapter_is_counted_there_across_files():
    codes: list[str] = [
        "Avant tout.",
        "\\reportpart{neutral}{Partie}{Sous-titre}{Chapeau.}\n\\chapter{Un}\nTexte un.",
        "Suite du chapitre un.\n\\addchap{Deux}\nTexte deux. \\chapter*{Trois}",
    ]
    parts: list[Part] = outline(codes)
    assert [part.title for part in parts] == ["Front matter", "Partie"]
    assert parts[0].counts == Counts(words=2)
    assert [(chapter.title, chapter.counts.words) for chapter in parts[1].chapters] == [
        ("Un", 7),
        ("Deux", 3),
        ("Trois", 1),
    ]


def test_an_empty_front_matter_is_left_out():
    (part,) = outline(["\\reportpart{neutral}{Partie}{}{}\n\\chapter{Un}"])
    assert part.title == "Partie"


def test_text_table(tree):
    parts: list[Part] = outline(
        read_tex(path) for path in content_files(tree.root, "fr")
    )
    assert format_text(parts).splitlines() == [
        "Part / chapter   Missions  Figures  Tables  Listings  Glossary  Citations  Words",
        "---------------  --------  -------  ------  --------  --------  ---------  -----",
        "Front matter            0        0       0         0         0          0     15",
        "  Remerciements         0        0       0         0         0          0     15",
        "Contexte                1        2       1         1         2          2     60",
        "  Introduction          1        2       1         1         2          2     51",
        "Total                   1        2       1         1         2          2     75",
    ]


def test_markdown_table(tree):
    parts: list[Part] = outline(
        read_tex(path) for path in content_files(tree.root, "fr")
    )
    assert format_markdown(parts).splitlines() == [
        "| Part / chapter | Missions | Figures | Tables | Listings | Glossary | Citations | Words |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        "| **Front matter** | **0** | **0** | **0** | **0** | **0** | **0** | **15** |",
        "| Remerciements | 0 | 0 | 0 | 0 | 0 | 0 | 15 |",
        "| **Contexte** | **1** | **2** | **1** | **1** | **2** | **2** | **60** |",
        "| Introduction | 1 | 2 | 1 | 1 | 2 | 2 | 51 |",
        "| **Total** | **1** | **2** | **1** | **1** | **2** | **2** | **75** |",
    ]


def test_main_prints_one_edition(tree, capsys):
    assert report_stats.main(["--root", str(tree.root)]) == 0
    french: str = capsys.readouterr().out
    assert "  Remerciements" in french
    assert (
        report_stats.main(
            ["--root", str(tree.root), "--lang", "en", "--format", "markdown"]
        )
        == 0
    )
    english: str = capsys.readouterr().out
    assert "| Acknowledgements |" in english
    assert "| **Context** |" in english
