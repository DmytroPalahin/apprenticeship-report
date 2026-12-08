# Changelog

All notable changes to this project are documented in this file.  
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): `[vMAJOR.MINOR.PATCH] - YYYY-MM-DD`

---

## [Unreleased]

### Changed

- **`.editorconfig`** is the file of my template, the same as in my other projects: the
  editor writes every text file in UTF-8 with `LF` line endings, one final newline and no
  space at the end of a line, and indents each file type as the project does. It corrects
  the indentation the previous file gave to `pyproject.toml`, to `social-preview/build.sh`
  and to the rulesets; its `apprenticeship-report` section holds what differs here: four
  spaces in the rulesets

---

## [v1.1.0] - 2026-12-08

Tooling and documentation around the report: its pages are those of v1.0.0.

### Added

- **Social preview** of the repository, the card shown when its link is shared: drawn in TikZ
  in the colours of the cover, in a dark and a light theme (`make social`)
- **Download table** in both READMEs: one row per edition, linking the PDF of the latest
  release
- **Acknowledgements** of the report in both READMEs, in the language of each; a test keeps
  the people a README thanks those of the report
- **VS Code** builds the report through `make`: build tasks and LaTeX Workshop recipes in
  `.vscode/`, no build and no formatting of LaTeX on save
- **`make draft FILE=src/<lang>/<path>.tex`**: the chapter of one file, as an editor names it
  (`make watch` takes it too)

---

## [v1.0.0] - 2026-12-07

First public edition: the six semester reports of the 2023-2026 apprenticeship, consolidated
into one report, in French and in English.

### Added

- **Report**, in two editions built from one structure (`src/main.tex`): context (the company
  presented once, the Data Lab and its technical environment, a map of the missions), three
  years with one chapter per semester and nineteen missions, a review of each mission, semester
  and year, a synthesis of the three years, a timeline of the company periods, the skills
  framework of the school, one glossary, one list of acronyms and one bibliography
- **Document class** `apprenticeship-report` (LuaLaTeX, KOMA-Script) in nine packages: languages,
  fonts, colours with one theme per year, layout, figures and TikZ styles, boxes (mission card,
  takeaways, notes, key figures), code listings, references (glossary, bibliography,
  cross-references), cover
- **Diagrams** drawn in TikZ and shared by both editions through `\bi{français}{English}`
- **Build**: `Makefile` and `src/.latexmkrc` (LuaLaTeX, biber, makeglossaries), partial builds of
  one chapter with `make draft ONLY=...`, build files kept outside the repository
- **Checks** (`scripts/`, Python with uv; Ruff, ty and pytest with the rules of the uv
  template): structure and parity of the two editions, references, glossary and bibliography
  keys, unused figures and entries, style and confidentiality rules, LaTeX log and PDF, links;
  tests that keep the rulesets, the workflows and the links of the documentation in agreement
  with the repository
- **Automation**: pre-commit hooks (file hygiene, Ruff, ty, pytest, actionlint and zizmor on
  the workflows, the sources of the report); one workflow that checks the sources and the
  scripts and builds both PDFs on every pull request, in a TeX Live image pinned to a digest,
  and publishes them with `gh release create` on a version tag; link check and Dependabot on
  the 1st and the 15th of the month
- **Branch and tag rules**: the rulesets of `.github/rulesets/`: `main` changes through pull
  requests with signed commits and a passing **CI** check, release tags are never moved or
  deleted
- **Documentation**: `README.md` and `README.fr.md`, `CONTRIBUTING.md` (commands, automation,
  branch rules, security settings, dependencies, commit convention, releases,
  troubleshooting), `docs/architecture.md`, `docs/authoring-guide.md`, issue forms and a pull
  request template

### Changed

Compared with the original semester reports:

- the company presentation, repeated in each report, appears once
- every mission follows the same structure and ends with a short review
- organisation charts are redrawn by role; names of people appear only on the cover and in the
  acknowledgements; evaluation sheets and signatures are not reproduced
- the last mission (SAS to Python migration with GitHub Copilot), in progress in the sixth
  report, is described in its final state
- glossaries and bibliographies are merged, cleaned and split into terms and acronyms

[Unreleased]: https://github.com/DmytroPalahin/apprenticeship-report/compare/v1.1.0...HEAD
[v1.1.0]: https://github.com/DmytroPalahin/apprenticeship-report/releases/tag/v1.1.0
[v1.0.0]: https://github.com/DmytroPalahin/apprenticeship-report/releases/tag/v1.0.0
