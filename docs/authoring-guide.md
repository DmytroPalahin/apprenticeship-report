# ✍️ Authoring guide

How the text of the report is organised and written. Read it before you add or change a chapter.
The layout itself (class, packages, build) is described in [architecture.md](./architecture.md).

- [Where things live](#-where-things-live)
- [Structure of a semester](#-structure-of-a-semester)
- [Commands of the class](#-commands-of-the-class)
- [Figures and diagrams](#%EF%B8%8F-figures-and-diagrams)
- [Glossary and bibliography](#-glossary-and-bibliography)
- [Labels and cross-references](#-labels-and-cross-references)
- [Writing rules](#%EF%B8%8F-writing-rules)
- [Confidentiality rules](#-confidentiality-rules)
- [Building one chapter](#-building-one-chapter)
- [Mission registry](#%EF%B8%8F-mission-registry)

---

## 📁 Where things live

```text
src/
├── main.tex                        structure of the report, shared by both editions
├── apprenticeship-report-fr.tex    French edition  (sets the language, reads main.tex)
├── apprenticeship-report-en.tex    English edition (sets the language, reads main.tex)
├── common/                         everything that is not translated
│   ├── apprenticeship-report.cls   document class
│   ├── packages/apr-*.sty          one package per concern
│   ├── figures/                    TikZ diagrams, bilingual through \bi{fr}{en}
│   ├── img/                        screenshots and charts, one folder per chapter
│   └── bibliography/references.bib
├── fr/                             French text
│   ├── metadata.tex
│   ├── glossary/{terms,acronyms}.tex
│   ├── front/ context/ synthesis/ appendices/
│   └── year-1/ year-2/ year-3/     one folder per year, one per semester inside
└── en/                             English text, same files as fr/
```

`main.tex` lists every content file with `\reportfile{<path>}`, which reads `<lang>/<path>.tex`.
A file that is not listed there is not part of the report.

---

## 🧱 Structure of a semester

A semester is one chapter. Its folder, for example `src/fr/year-2/s1/`, contains:

| File | Content |
| --- | --- |
| `opening.tex` | `\chapter{...}`, `\label{chap:y2s1}`, `\chapterlead{...}`, one or two paragraphs that frame the semester, and a table of its missions |
| `<mission>.tex` | one file per mission, see below |
| `review.tex` | `\section{Bilan du semestre}` with `\label{sec:y2s1-review}`: what was delivered, skills gained, difficulties and lessons, transition to the next semester |

A mission file always has the same skeleton:

```latex
\mission{Titre de la mission}{y2s1-sas-connection}

\missioncard{
  period       = {Juin -- août 2024},
  context      = {Une phrase : d'où vient le besoin.},
  objective    = {Une phrase : ce qu'il fallait obtenir.},
  role         = {Ce que j'ai fait moi-même.},
  team         = {Avec qui (des rôles, jamais des noms).},
  stack        = {TypeScript, SASPy, JSON, VS Code API},
  deliverables = {Ce qui a été livré.},
  skills       = {C4.3 Intégration de logiciels},
}

\subsection{Contexte et objectifs}
...
\subsection{Démarche}            % or: Architecture, Méthodologie, Mise en œuvre...
...
\subsection{Résultats}
...
\subsection{Difficultés et enseignements}
...

\begin{takeaways}
  \begin{itemize}
    \item Ce que la mission a apporté à l'équipe.
    \item Ce que j'ai appris.
    \item Ce qui reste ouvert ou ce qui a suivi.
  \end{itemize}
\end{takeaways}
```

Only the keys of `\missioncard` that you give are printed. `period`, `objective`, `stack` and
`deliverables` are expected for every mission; `skills` takes the codes of the Sup Galilée skills
framework (C0.1 to C7.3) when the source names them.

A mission takes three to six pages. Every mission ends with a `takeaways` box: it is the
mini-conclusion of the mission, three to five items.

---

## 🧩 Commands of the class

### Structure

| Command | Use |
| --- | --- |
| `\reportpart{<theme>}{<title>}{<subtitle>}{<lead>}` | full-page opener of a part; themes: `neutral`, `yearone`, `yeartwo`, `yearthree` |
| `\chapter{...}`, `\chapterlead{...}` | chapter title and its introduction in larger italic |
| `\mission[<short title>]{<title>}{<label>}` | a mission: a section on a new page, labelled `mis:<label>` |
| `\section`, `\subsection`, `\subsubsection` | standard; inside a mission use only the last two |

### Boxes

| Command | Use |
| --- | --- |
| `\missioncard{key = {value}, ...}` | summary card under a mission title |
| `\begin{takeaways}[<title>]` | conclusion of a mission; the default title is "Bilan de la mission" |
| `\begin{note}[<title>]` | side remark |
| `\begin{confidentiality}` | says what was masked or left out, and why |
| `\begin{keyfigures}[<columns>]` with `\keyfigure{<value>}{<label>}` | a row of figures; default three columns. Only figures that the source states |
| `\pill{<text>}` | small technology label, inline |

### Code

```latex
\begin{codeblock}{python}{Légende du listing}{lst:y3s2-migrated-script}
...
\end{codeblock}
```

Languages: `python`, `sas`, `sql`, `bash`, `typescript`, `json`, `yaml`, `toml`, `markdown`, `text`.
Inline: `\code{pl.scan\_parquet}` for code and `\file{utils/sas\_common.py}` for paths (escape `_`,
`#`, `%`, `&` as usual). Keep lines under 95 characters. A listing may contain ASCII and the
accented letters of French, nothing else: no `œ`, arrow, long dash or box-drawing character.

### Text

| Command | Use |
| --- | --- |
| `\enquote{...}` | quotation marks of the language |
| `\gls{key}`, `\glspl{key}`, `\Gls{key}` | a term of the glossary or an acronym, printed with the name of its entry |
| `\glslink{key}{<text>}` | the same link, with the words you choose |
| `\cite{key}` | a source of `references.bib` |
| `\cref{label}`, `\Cref{label}` | "figure 4.2", "mission 4.1", "tableau 4.1"; never write the word yourself |
| `\link{<url>}{<text>}` | coloured hyperlink; plain `\url{...}` for a visible address |
| `\bi{<français>}{<English>}` | text that depends on the edition; only in `common/` |

---

## 🖼️ Figures and diagrams

A figure is declared in the language file; what it shows lives in `common/`:

```latex
\begin{figure}[htbp]
  \centering
  \input{common/figures/y2s2-transfer-pipeline}
  \caption{Chaîne de transfert des fichiers du partage SMB vers AWS S3.}\label{fig:y2s2-transfer-pipeline}
\end{figure}
```

**Diagrams** are drawn with TikZ in `src/common/figures/<chapter-id>-<name>.tex`. The file contains
only the `tikzpicture`, uses the `apr` style, and writes every visible word with `\bi{fr}{en}` so
that one drawing serves both editions:

```latex
\begin{tikzpicture}[apr]
  \node[store] (smb) {\bi{Partage SMB}{SMB share}};
  \node[box, right=of smb] (script) {\bi{Script de transfert}{Transfer script}};
  \node[store, right=of script] (s3) {AWS S3};
  \draw[flow] (smb) -- node[edge label, above] {\bi{lecture}{read}} (script);
  \draw[flow strong] (script) -- (s3);
\end{tikzpicture}
```

Styles of `apr-figures.sty`:

| Kind | Styles |
| --- | --- |
| Nodes | `box`, `box strong`, `box muted`, `box accent`, `box good`, `box bad`, `store`, `decision`, `step number`, `group` (with `fit`), `group title`, `note text` |
| Edges | `flow`, `flow strong`, `flow dashed`, `link`, `edge label` |
| Charts | `\begin{axis}[apr axis, ...]` (pgfplots) |

A diagram must fit the text width (154 mm). Give a mission at least one diagram when it clarifies
an architecture, a workflow or a before/after; do not draw one that only repeats a list.

**Images** (screenshots, charts exported from notebooks) go to `src/common/img/<chapter-id>/` with
kebab-case names, and are included relative to `common/img/`:

```latex
\screenshot[width=.85\linewidth]{y3s2/session-management-status-bar}   % framed, with a shadow
\includegraphics[width=.8\linewidth]{y3s1/call-reasons-confusion-matrix}
```

**Tables** use `booktabs` and `tabularx`, with `\hd{...}` for header cells and the column types
`L` (ragged-right, takes the free width) and `P{<width>}`:

```latex
\begin{table}[htbp]
  \centering\small
  \caption{Bibliothèques comparées pour le transfert.}\label{tab:y2s2-libraries}
  \begin{tabularx}{\linewidth}{@{}P{30mm}LL@{}}
    \toprule
    \hd{Bibliothèque} & \hd{Points forts} & \hd{Limites} \\
    \midrule
    fsspec & ... & ... \\
    \bottomrule
  \end{tabularx}
\end{table}
```

---

## 📚 Glossary and bibliography

**Glossary.** Terms are in `src/<lang>/glossary/terms.tex`, acronyms in `acronyms.tex`:

```latex
\term{kedro}{Kedro}{Framework Python libre qui structure un projet de données en pipelines reproductibles.}
\acronym{gpu}{GPU}{Graphics Processing Unit}{Processeur graphique, utilisé pour le calcul parallèle.}
```

Use `\gls{key}` at the first meaningful occurrence of a term in each mission, not at every
occurrence. An entry that no text uses is not printed.

**Bibliography.** Sources are in `src/common/bibliography/references.bib` (biblatex, biber). Web
pages are `@online` entries with `url`, and `urldate` when known. Cite only real sources that you
can name precisely: official documentation, books, papers. Never invent a reference.

When the name of an entry does not fit the sentence (a plural, a capital at the start of a
sentence, an elision), either give the entry the right forms once, with the options `text=` and
`plural=`, or write the words yourself at that place with `\glslink{key}{les mots exacts}`.

---

## 🔗 Labels and cross-references

| Object | Label | Example |
| --- | --- | --- |
| Part | `part:<id>` | `part:y2` |
| Chapter | `chap:<id>` | `chap:y2s1` |
| Mission | set by `\mission`: `mis:<chapter-id>-<slug>` | `mis:y2s1-sas-connection` |
| Section, subsection | `sec:<chapter-id>-<slug>` | `sec:y2s1-review` |
| Figure | `fig:<chapter-id>-<slug>` | `fig:y2s1-platform-architecture` |
| Table | `tab:<chapter-id>-<slug>` | `tab:y2s1-missions` |
| Listing | `lst:<chapter-id>-<slug>` | `lst:y2s1-connection-settings` |

Chapter ids: `y1s1`, `y1s2`, `y2s1`, `y2s2`, `y3s1`, `y3s2`. Labels are identical in both editions.
Refer to another mission with `\cref{mis:...}` and the labels of the [mission registry](#%EF%B8%8F-mission-registry).

---

## 🖋️ Writing rules

- **Faithful to the sources.** The report consolidates six semester reports. Restructure, clarify
  and explain as much as needed, but never invent a fact, a figure, a date, a name or a result.
  General explanations of well-known technologies may be added from your own knowledge.
- **Retrospective.** The apprenticeship ended in August 2026. Write in the first person, in the
  past (passé composé in French): "j'ai développé", not "je développe"; no "actuellement".
- **One mission, one story**: why it was needed, what was done and how, what came out of it, what
  was hard and what it taught.
- **French typography**: accents everywhere, including capitals (É, À); `\enquote{...}`; a
  non-breaking space before a reference (`la~\cref{...}`, `voir~\cite{...}`); `80\,\%`;
  `--` for ranges (`2023--2026`); `\og`/`\fg` are not needed.
- **No manual layout**: no `\\` to end paragraphs, no `\vspace`, `\newpage`, `\noindent`,
  `\bigskip`. A blank line ends a paragraph; the class does the rest.
- **Emphasis** with `\textbf{...}` on the few key notions of a paragraph, `\emph{...}` for foreign
  words. No underlining.
- **Lists** for enumerations of three items or more; sentences otherwise.
- **Technology names** are written as their projects write them: VS Code, JupyterHub, GitLab CI,
  AWS S3, PostgreSQL, scikit-learn, pandas, code-server.

---

## 🔒 Confidentiality rules

The repository is public. The original reports were not.

- **People**: no names of colleagues, managers or teachers in the body of the report; use roles
  ("mon maître d'apprentissage", "le responsable du Data Lab"). Names appear only on the cover and
  in the acknowledgements. Each README repeats the acknowledgements of its language: when
  `front/acknowledgements.tex` changes, copy the text to `README.md` or `README.fr.md`; a test
  fails while the two thank different people.
- **Never**: signatures, evaluation sheets and remarks of the tutors, photos of people,
  organisation charts with names.
- **Figures and charts**: only those that the original reports already publish in an anonymised
  form. Keep their confidentiality notes, in a `confidentiality` box.
- **Screenshots**: look at every image before you reuse it. Leave it out when it shows a person's
  name or login, an e-mail address, a host name, an internal URL, a server address or real
  business data.
- **Code**: only the anonymised, simplified examples of the original reports.

When in doubt, leave it out and say so in a `confidentiality` box.

---

## 🔨 Building one chapter

```bash
make draft ONLY=year-2/s1            # one chapter of the French edition, in a few seconds
make draft ONLY=year-2/s1 L=en       # the same chapter of the English edition
make fr                              # the whole French edition
```

`ONLY` takes one or several path prefixes separated by commas. The PDF and its log are written
outside the repository, in `$(BUILD_DIR)/draft-<lang>/`; the command prints the path. Without
`make`:

```bash
cd src
REPORT_ONLY=year-2/s1 latexmk -outdir=/tmp/apr-build/y2s1 -auxdir=/tmp/apr-build/y2s1 apprenticeship-report-fr.tex
```

A chapter is ready when it builds without error, without undefined reference or citation, and
without `Overfull \hbox` wider than 2 pt, and when `make lint` accepts it in both editions.

---

## 🗂️ Mission registry

| Chapter | File (`src/<lang>/...`) | Label | Mission |
| --- | --- | --- | --- |
| `y1s1` | `year-1/s1/kedro` | `mis:y1s1-kedro` | Kedro: pipelines de données reproductibles |
| `y1s1` | `year-1/s1/mlflow` | `mis:y1s1-mlflow` | MLflow: suivi du cycle de vie des modèles |
| `y1s1` | `year-1/s1/sas-training` | `mis:y1s1-sas-training` | Formation SAS |
| `y1s1` | `year-1/s1/table-comparison` | `mis:y1s1-table-comparison` | Comparaison de deux tables (SAS et DataLake S3) et recherche d'incohérences |
| `y1s2` | `year-1/s2/vscode-extension` | `mis:y1s2-vscode-extension` | Création d'une extension VS Code |
| `y1s2` | `year-1/s2/callbot-dashboard` | `mis:y1s2-callbot-dashboard` | Analyse des données du callbot Zaion et tableau de bord Apache Superset |
| `y2s1` | `year-2/s1/platform-upgrade` | `mis:y2s1-platform-upgrade` | Mise à jour de VS Code et de ses extensions sur la plateforme |
| `y2s1` | `year-2/s1/sas-connection` | `mis:y2s1-sas-connection` | Connexion SAS dans VS Code |
| `y2s1` | `year-2/s1/callbot-performance` | `mis:y2s1-callbot-performance` | Analyse des performances du callbot Zaion |
| `y2s2` | `year-2/s2/smb-to-s3` | `mis:y2s2-smb-to-s3` | Automatisation du transfert de fichiers de SMB vers AWS S3 |
| `y2s2` | `year-2/s2/ruff-basedpyright` | `mis:y2s2-ruff-basedpyright` | Intégration de Ruff et BasedPyright sur la plateforme |
| `y2s2` | `year-2/s2/credentials-interface` | `mis:y2s2-credentials-interface` | Interface sécurisée de gestion des identifiants |
| `y3s1` | `year-3/s1/callbot-evaluation` | `mis:y3s1-callbot-evaluation` | Analyse et évaluation de la performance du callbot |
| `y3s1` | `year-3/s1/credentials-evolution` | `mis:y3s1-credentials-evolution` | Évolution de l'interface de gestion des identifiants |
| `y3s1` | `year-3/s1/remote-servers-extension` | `mis:y3s1-remote-servers-extension` | Extension VS Code de gestion des serveurs distants |
| `y3s2` | `year-3/s2/session-management` | `mis:y3s2-session-management` | Extension session-management: sessions JupyterHub |
| `y3s2` | `year-3/s2/resource-monitoring` | `mis:y3s2-resource-monitoring` | Extension user-resource-monitoring: ressources système |
| `y3s2` | `year-3/s2/sas-inventory` | `mis:y3s2-sas-inventory` | Inventaire et analyse des programmes SAS |
| `y3s2` | `year-3/s2/sas-migration` | `mis:y3s2-sas-migration` | Migration automatisée de SAS vers Python avec GitHub Copilot |
