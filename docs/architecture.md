# 🏗️ Architecture

How the repository turns a set of LaTeX files into two checked PDFs, and why it is built this way.
To write or change the text of the report, read the [authoring guide](./authoring-guide.md).

- [Overview](#-overview)
- [Layout of the repository](#-layout-of-the-repository)
- [One structure, two editions](#-one-structure-two-editions)
- [The document class](#-the-document-class)
- [Build](#-build)
- [Checks](#-checks)
- [CI/CD](#-cicd)
- [Design decisions](#-design-decisions)

---

## 🔭 Overview

```mermaid
flowchart LR
    subgraph sources["src/"]
        main["main.tex<br/>structure"]
        fr["fr/<br/>French text"]
        en["en/<br/>English text"]
        common["common/<br/>class, diagrams,<br/>images, bibliography"]
    end

    subgraph build["latexmk"]
        lualatex["LuaLaTeX"]
        biber["biber"]
        glossaries["makeglossaries"]
    end

    subgraph checks["scripts/"]
        lint["sources:<br/>structure, references, style"]
        verify["output:<br/>log and PDF"]
    end

    main --> lualatex
    fr --> lualatex
    en --> lualatex
    common --> lualatex
    lualatex <--> biber
    lualatex <--> glossaries
    lualatex --> pdf["dist/<br/>apprenticeship-report-fr.pdf<br/>apprenticeship-report-en.pdf"]

    sources --> lint
    pdf --> verify
    verify --> release["GitHub release<br/>(tag vX.Y.Z)"]
```

Three ideas shape everything else:

1. **The structure of the report is written once.** `src/main.tex` lists the parts, chapters and
   missions; the French and the English texts fill the same slots. The two editions cannot drift
   apart in structure, and a script verifies that they do not drift apart in content.
2. **What can be checked by a machine is checked by a machine.** Broken references, unused
   glossary entries, a figure missing in one language, a name that should not be published, a
   line that overflows the margin: each of these fails a command, locally and in CI.
3. **The repository contains sources, not products.** PDFs are built by CI and published as
   release assets; nothing generated is committed.

---

## 📁 Layout of the repository

```text
.
├── src/                                  everything LaTeX
│   ├── main.tex                          structure of the report, shared by both editions
│   ├── apprenticeship-report-fr.tex      root file of the French edition
│   ├── apprenticeship-report-en.tex      root file of the English edition
│   ├── .latexmkrc                        how latexmk builds: LuaLaTeX, biber, makeglossaries
│   ├── common/                           what is not translated
│   │   ├── apprenticeship-report.cls     document class
│   │   ├── packages/                     apr-*.sty, one per concern
│   │   ├── metadata.tex                  author, tutors, logos
│   │   ├── figures/                      TikZ diagrams, bilingual
│   │   ├── img/                          logos, screenshots, charts
│   │   └── bibliography/references.bib
│   ├── fr/                               French text: front matter, context, three years,
│   │   └── ...                           synthesis, appendices, glossary, metadata
│   └── en/                               English text: the same files as fr/
├── scripts/                              checks of the sources and of the PDFs (Python, uv)
├── tests/                                unit tests of the scripts
├── docs/                                 this file, the authoring guide, README previews
├── social-preview/                       card shown when the repository is shared (TikZ, PNG)
├── .github/                              workflows, rulesets of main and of the tags, Dependabot
├── .vscode/                              build tasks and LaTeX Workshop recipes: the editor runs make
├── .editorconfig                         how the editor writes each file type: encoding, line endings, indentation
├── Makefile                              every command, the same locally and in CI
├── pyproject.toml, uv.lock               Python tools and their pinned versions
└── .pre-commit-config.yaml               checks that run before each commit
```

---

## 🌍 One structure, two editions

A root file contains two lines: it names the language, then reads the shared structure.

```latex
% src/apprenticeship-report-fr.tex
\newcommand*{\reportlang}{fr}
\input{main}
```

`main.tex` loads the class with that language and lists the content:

```latex
\documentclass[\reportlang]{apprenticeship-report}
...
\reportfile{year-2/s1/opening}          % reads src/<lang>/year-2/s1/opening.tex
\reportfile{year-2/s1/platform-upgrade}
```

Three mechanisms keep the editions aligned:

| What | Shared how |
| --- | --- |
| Order of parts, chapters and missions | listed once in `main.tex` |
| Diagrams | one TikZ file in `common/figures/`; every label is `\bi{français}{English}` |
| Labels, citation keys, glossary keys | identical in both trees, enforced by `scripts/check_structure.py` |

Strings printed by the class itself ("Fiche mission" / "Mission sheet", "Bilan de la mission" /
"Mission takeaways") are defined once in `apr-i18n.sty`.

---

## 🧩 The document class

`apprenticeship-report.cls` loads KOMA-Script `scrreprt` and then one package per concern. Each
file starts with a comment that lists the commands it provides.

| Package | Concern |
| --- | --- |
| `apr-i18n.sty` | babel, quotation marks, `\bi`, the strings of the class in both languages |
| `apr-fonts.sty` | Source Serif 4 (text), Inter (headings), JetBrains Mono (code), Font Awesome icons |
| `apr-colors.sty` | palette, and the theme of the current part (`\aprsettheme`) |
| `apr-layout.sty` | page, headings, running heads, lists, table of contents; `\reportpart`, `\mission`, `\chapterlead` |
| `apr-figures.sty` | tables, captions, the TikZ styles of the diagrams, pgfplots |
| `apr-boxes.sty` | `\missioncard`, `takeaways`, `note`, `confidentiality`, `keyfigures`, `\pill`, `\screenshot` |
| `apr-code.sty` | the `codeblock` listings and their languages, `\code`, `\file` |
| `apr-refs.sty` | hyperref, cleveref, biblatex, glossaries; `\term`, `\acronym`, the two glossary styles |
| `apr-titlepage.sty` | metadata commands, PDF properties, the cover |

Two details are worth knowing.

**Themes.** Every coloured element uses the colour `aprtheme`. `\reportpart{yeartwo}{...}` points
it at the colour of the second year, so the headings, boxes, rules, diagrams and even the table
of contents of that part follow, without any colour being named in the text.

**Glossary sort keys.** `makeindex` compares bytes, so "Épargne" would be filed after "Z". The
`\term` and `\acronym` commands compute the sort key of an entry in Lua: its name, decomposed
(NFD), stripped of combining marks and lower-cased. Authors never write a sort key.

---

## 🔨 Build

`latexmk` drives everything, configured by `src/.latexmkrc`:

```text
lualatex  →  biber (bibliography)  →  makeglossaries (terms, acronyms)  →  lualatex × n
```

- `make`, `make fr`, `make en` build in `BUILD_DIR` (outside the repository, `/tmp` by default)
  and copy the finished PDFs to `dist/`.
- `make draft ONLY=year-2/s1` builds one chapter. The class reads the environment variable
  `REPORT_ONLY` and `\reportfile` skips every file whose path does not start with one of its
  prefixes; the cover and the table of contents are skipped too.
- Fonts are loaded by file name from the TeX distribution: no system font, no font-name
  database, the same pages on every machine.

The only platform-specific code is a workaround in `.latexmkrc`: on macOS, the `biber` shipped
with TeX Live unpacks itself with a `lipo` option that recent Xcode command line tools removed.
When `biber` cannot start, a single-architecture copy is cut once and used instead.

---

## ✅ Checks

| Command | Script | Needs LaTeX | What it guarantees |
| --- | --- | --- | --- |
| `make lint` | `check_structure.py` | no | every file of `main.tex` exists in each edition, no stray file; both editions have the same headings, labels, figures, listings and citations in the same order; both glossaries have the same keys |
| | `check_references.py` | no | labels are unique and well named; every reference, citation and glossary key resolves; no bibliography entry, glossary entry, diagram or image is left unused |
| | `check_style.py` | no | no manual layout, no leftover marker; no person's name outside the acknowledgements, no e-mail address, no internal URL |
| `make verify` | `check_build.py` | after a build | the log has no undefined reference, missing character or overfull line; the PDF has its metadata, embedded fonts, extractable text and no `??` |
| `make links` | `check_links.py` | no | every URL of the bibliography and of the text still answers |
| `make test` | Ruff, ty, pytest | no | the scripts themselves are formatted, linted, type-checked and tested; the rulesets, the workflows, the editor files and the links of the documentation agree with the repository |
| `make hooks` | pre-commit | no | the hooks on every file: file hygiene, actionlint and zizmor on the workflows, and the checks above |
| `make check` | `lint`, `test`, a fresh `build`, `verify` | yes | what CI runs, hooks and links apart |

The same checks run in three places, each a safety net for the previous one: the pre-commit
hooks on the staged files, `make check` before a push, and CI on every pull request.

---

## 🤖 CI/CD

| Workflow | When | What |
| --- | --- | --- |
| [`ci.yml`](../.github/workflows/ci.yml) | every pull request, every push to `main` | job *Sources and scripts*: the hooks on every file, `make lint`, `make test`; job *Build*, once per edition in the official TeX Live image, pinned to a digest: `make build`, `make verify`, the PDF as an artifact; job *CI*: passes when the others passed, the one check `main` requires |
| | a tag `vX.Y.Z` | the same jobs, then job *Release*: `gh release create` publishes both PDFs with the notes of that version from `CHANGELOG.md` |
| [`links.yml`](../.github/workflows/links.yml) | the 1st and the 15th of the month, or by hand | `make links` |
| [Dependabot](../.github/dependabot.yml) | the 1st and the 15th of the month | grouped pull requests for the GitHub Actions (pinned by commit), the Python packages and the pre-commit hooks |

Two rulesets, kept as files in [`.github/rulesets/`](../.github/rulesets) and sent to GitHub
with `gh api`, protect the result: `main` only changes through a pull request whose commits are
signed and whose **CI** check passed on an up-to-date branch; a release tag is never moved or
deleted. [CONTRIBUTING.md](../CONTRIBUTING.md#-branch-and-tag-rules) describes them, with the
security settings of the repository.

The README links to `releases/latest/download/apprenticeship-report-<lang>.pdf`: publishing a
release is all it takes to update what readers download.

---

## 🧭 Design decisions

| Decision | Reason |
| --- | --- |
| LuaLaTeX rather than pdfLaTeX | OpenType fonts by file name, Unicode sources, Lua for the glossary sort keys and the partial builds |
| KOMA-Script as base class | fine control of headings, running heads and table of contents without patching LaTeX internals |
| One package per concern | a change of the code listings cannot break the cover; each file is short enough to be read in one go |
| Structure in `main.tex`, text in `fr/` and `en/` | an edition cannot miss a chapter; translation is a file-by-file task |
| Diagrams in TikZ with `\bi` | drawn once for both languages, in the fonts and colours of the report, reviewable in a diff |
| biber and `@online` entries | dates of access, URL handling and Unicode names that BibTeX styles handle poorly |
| PDFs published as release assets, not committed | a 10 MB binary rewritten at each change would bloat the history; a release is the reviewed version |
| Build directory outside the repository | the working copy may live in a synchronised folder; thousands of auxiliary files should not |
| Checks in Python scripts rather than in the Makefile | they are unit-tested, readable, and give `file:line` messages |
| One required check, the job *CI* | the other jobs can be renamed or split without touching the ruleset; a test fails when the ruleset names a job the workflow no longer has |
| Rulesets as files, applied with `gh` | the rules of `main` are reviewed and versioned like the code; a one-line comparison tells whether GitHub still holds them |
| Release published by `gh`, in the workflow that builds | no third-party action in the only job that can write; the PDFs of a release are the ones the checks of the same run accepted |
| TeX Live image pinned to a digest, no cache in the build | the same commit gives the same PDF; nothing a release publishes comes from a cache |
| Names of people only in the acknowledgements, enforced by a script | the repository is public; a rule that is not checked is eventually broken |
| Editor files that only call `make` | one way to build: the button of the editor, the terminal and CI run the same commands; a test fails when a task names a target the Makefile no longer has |
