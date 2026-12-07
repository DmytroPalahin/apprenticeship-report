# Changelog

All notable changes to this project are documented in this file.  
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): `[vMAJOR.MINOR.PATCH] - YYYY-MM-DD`

---

## [Unreleased]

### Added

- **Branch and tag rules**: the rulesets of `.github/rulesets/` (`main` changes through pull
  requests with signed commits and a passing **CI** check, release tags are never moved or
  deleted), a **CI** job that sums up each run, and tests that keep the rulesets and the
  workflows in agreement
- **Documentation**: `CONTRIBUTING.md` describes the branch and tag rules, the path of a change
  (issue, branch, pull request), signed commits, the security settings, the dependencies and a
  release through a pull request; a test checks every link of the Markdown files; an issue form
  for a change of the repository

### Changed

- **Git files**: `.gitattributes` and `.gitignore` follow the current default files; the
  `.gitignore` ends with the rules of this project (the PDFs and the makeglossaries style file
  that an editor writes in `src/`)

---

## [v1.0.0] - 2026-11-30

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
- **Checks** (`scripts/`, Python with uv, Ruff and pytest): structure and parity of the two
  editions, references, glossary and bibliography keys, unused figures and entries, style and
  confidentiality rules, LaTeX log and PDF, links
- **Automation**: pre-commit hooks, CI on every pull request (sources, scripts, both PDFs),
  release workflow that publishes the PDFs on a tag, link check twice a month, Dependabot
- **Documentation**: `README.md` and `README.fr.md`, `CONTRIBUTING.md`,
  `docs/architecture.md`, `docs/authoring-guide.md`

### Changed

Compared with the original semester reports:

- the company presentation, repeated in each report, appears once
- every mission follows the same structure and ends with a short review
- organisation charts are redrawn by role; names of people appear only on the cover and in the
  acknowledgements; evaluation sheets and signatures are not reproduced
- the last mission (SAS to Python migration with GitHub Copilot), in progress in the sixth
  report, is described in its final state
- glossaries and bibliographies are merged, cleaned and split into terms and acronyms

[Unreleased]: https://github.com/DmytroPalahin/apprenticeship-report/compare/v1.0.0...HEAD
[v1.0.0]: https://github.com/DmytroPalahin/apprenticeship-report/releases/tag/v1.0.0
