"""A small report in two editions, written in a temporary folder for each test.

The tree follows docs/authoring-guide.md and passes every check: a test changes one thing
in it and looks at what the check says.
"""

from pathlib import Path

import pytest

from texsource import Finding, format_finding, ordered

MAIN: str = r"""% structure of the fixture
\documentclass[\reportlang]{apprenticeship-report}
\input{common/metadata}
\input{\reportlang/metadata}
\begin{document}
\reportfile{front/acknowledgements}
\reportfile{context/opening}
\reportfile{context/introduction}
% \reportfile{context/removed}
\reportfile{year-1/s1/kedro}
\end{document}
"""

METADATA: str = r"""\reportauthor{Ada Lovelace}
\reporttutor{Alan Turing}
\reportmentor{Grace Hopper}
\reportlogos{
  logos/school.jpg|12mm,
}
"""

BIBLIOGRAPHY: str = r"""% bibliography of the fixture: `ids` lists the former keys of an entry
@online{kedro_docs,
  author = {{Kedro}},
  title  = {Kedro documentation},
  url    = {https://docs.kedro.org/en/stable/a%20b},
  ids    = {kedro, kedro_old},
}

@book{pipelines,
  author = {Doe, Jane},
  title  = {Data {Pipelines}},
  year   = 2020,
}
"""

FIGURE: str = r"""% Pipeline of the mission.
\begin{tikzpicture}[apr]
  \node[box] (raw) {\bi{Données\\brutes}{Raw\\data}};
\end{tikzpicture}
"""

FRENCH: dict[str, str] = {
    "metadata.tex": r"\reporttitle{Rapport d'alternance}" + "\n",
    "glossary/terms.tex": r"""% termes
\term{kedro}{Kedro}{Framework Python qui organise un projet en \glspl{pipeline}.}
\term{pipeline}{Pipeline}{Suite d'étapes de traitement.}
""",
    "glossary/acronyms.tex": r"""\acronym{api}{API}{Application Programming Interface}{Interface de programmation.}
""",
    "front/acknowledgements.tex": r"""\addchap{Remerciements}\label{chap:acknowledgements}

Je remercie Monsieur Alan Turing, mon tuteur, Madame Grace Hopper
et Monsieur Jean-Paul DUPONT.
""",
    "context/opening.tex": r"""\reportpart{neutral}{Contexte}{L'entreprise et l'équipe}{Avant les missions, le décor.}
\label{part:context}
""",
    "context/introduction.tex": r"""\chapter{Introduction}\label{chap:introduction}

Ce rapport présente une mission, la~\cref{mis:y1s1-kedro}.
""",
    "year-1/s1/kedro.tex": r"""\mission{Kedro : des pipelines reproductibles}{y1s1-kedro}

\missioncard{
  period = {Octobre 2023 \\ janvier 2024},
  stack  = {Python, Kedro},
}

\subsection{Contexte}\label{sec:y1s1-kedro-context}

J'ai étudié \gls{kedro}~\cite{kedro, pipelines} et son \gls{api} (\cref{fig:y1s1-pipeline,tab:y1s1-tools}).

\begin{figure}[htbp]
  \centering
  \input{common/figures/y1s1-pipeline}
  \caption{Le pipeline de la mission.}\label{fig:y1s1-pipeline}
\end{figure}

\begin{figure}[htbp]
  \centering
  \screenshot[width=.8\linewidth]{y1s1/catalog}
  \caption{Le catalogue de données.}\label{fig:y1s1-catalog}
\end{figure}

\begin{table}[htbp]
  \caption{Les outils comparés.}\label{tab:y1s1-tools}
  \begin{tabularx}{\linewidth}{@{}LL@{}}
    \hd{Outil} & \hd{Rôle} \\
    Kedro & pipelines \\
  \end{tabularx}
\end{table}

\begin{codeblock}{python}{Un nœud du pipeline.}{lst:y1s1-node}
def node(rate):
    return "%d %%" % rate  # TODO: a listing is not checked
\end{codeblock}

\begin{takeaways}
  \begin{itemize}
    \item Un pipeline se relance étape par étape.
  \end{itemize}
\end{takeaways}
""",
}

ENGLISH: dict[str, str] = {
    "metadata.tex": r"\reporttitle{Apprenticeship report}" + "\n",
    "glossary/terms.tex": r"""% terms
\term{kedro}{Kedro}{Python framework that organises a project as \glspl{pipeline}.}
\term{pipeline}{Pipeline}{Sequence of processing steps.}
""",
    "glossary/acronyms.tex": r"""\acronym{api}{API}{Application Programming Interface}{}
""",
    "front/acknowledgements.tex": r"""\addchap{Acknowledgements}\label{chap:acknowledgements}

I thank Mr Alan Turing, my tutor, Ms Grace Hopper
and Mr Jean-Paul DUPONT.
""",
    "context/opening.tex": r"""\reportpart{neutral}{Context}{The company and the team}{Before the missions, the setting.}
\label{part:context}
""",
    "context/introduction.tex": r"""\chapter{Introduction}\label{chap:introduction}

This report presents one mission, \cref{mis:y1s1-kedro}.
""",
    "year-1/s1/kedro.tex": r"""\mission{Kedro: reproducible pipelines}{y1s1-kedro}

\missioncard{
  period = {October 2023 \\ January 2024},
  stack  = {Python, Kedro},
}

\subsection{Context}\label{sec:y1s1-kedro-context}

I studied \gls{kedro}~\cite{pipelines, kedro} and its \gls{api}
(\cref{fig:y1s1-pipeline,tab:y1s1-tools}).

\begin{figure}[htbp]
  \centering
  \input{common/figures/y1s1-pipeline}
  \caption{The pipeline of the mission.}\label{fig:y1s1-pipeline}
\end{figure}

\begin{figure}[htbp]
  \centering
  \screenshot[width=.8\linewidth]{y1s1/catalog}
  \caption{The data catalogue.}\label{fig:y1s1-catalog}
\end{figure}

\begin{table}[htbp]
  \caption{The tools compared.}\label{tab:y1s1-tools}
  \begin{tabularx}{\linewidth}{@{}LL@{}}
    \hd{Tool} & \hd{Role} \\
    Kedro & pipelines \\
  \end{tabularx}
\end{table}

\begin{codeblock}{python}{A node of the pipeline.}{lst:y1s1-node}
def node(rate):
    return "%d %%" % rate
\end{codeblock}

\begin{takeaways}
  \begin{itemize}
    \item A pipeline is run again step by step.
  \end{itemize}
\end{takeaways}
""",
}


class Tree:
    """The fixture report: ``root`` is the repository, the other paths are under src/."""

    def __init__(self, root: Path) -> None:
        self.root: Path = root

    def path(self, name: str) -> Path:
        return self.root / "src" / name

    def write(self, name: str, content: str | bytes) -> Path:
        path: Path = self.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def read(self, name: str) -> str:
        return self.path(name).read_text(encoding="utf-8")

    def replace(self, name: str, old: str, new: str) -> None:
        """Replace ``old``, which must be there, by ``new`` in a file."""
        text: str = self.read(name)
        assert old in text, f"{old!r} is not in {name}"
        self.write(name, text.replace(old, new))

    def append(self, name: str, text: str) -> None:
        self.write(name, self.read(name) + text)

    def remove(self, name: str) -> None:
        self.path(name).unlink()

    def lines(self, findings: list[Finding]) -> list[str]:
        """Findings as the scripts print them, in the same order."""
        return [format_finding(finding, self.root) for finding in ordered(findings)]


@pytest.fixture
def tree(tmp_path: Path) -> Tree:
    report: Tree = Tree(tmp_path)
    report.write("main.tex", MAIN)
    report.write("common/metadata.tex", METADATA)
    report.write("common/bibliography/references.bib", BIBLIOGRAPHY)
    report.write("common/figures/y1s1-pipeline.tex", FIGURE)
    report.write("common/img/logos/school.jpg", b"jpeg")
    report.write("common/img/y1s1/catalog.png", b"png")
    for language, files in (("fr", FRENCH), ("en", ENGLISH)):
        for name, text in files.items():
            report.write(f"{language}/{name}", text)
    return report
