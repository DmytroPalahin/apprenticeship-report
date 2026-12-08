<div align="center">

# 📘 Apprenticeship Report 2023 – 2026

**Three years of data engineering and MLOps at the Sogécap Data Lab, Société Générale Assurances**

Sup Galilée engineering degree (2026) · nineteen missions · one LaTeX structure, two editions (FR / EN) · built and checked by GitHub Actions

[![CI](https://img.shields.io/github/actions/workflow/status/DmytroPalahin/apprenticeship-report/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/DmytroPalahin/apprenticeship-report/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/DmytroPalahin/apprenticeship-report?label=latest%20edition&color=008080)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest)
[![Last commit](https://img.shields.io/github/last-commit/DmytroPalahin/apprenticeship-report?color=008080)](https://github.com/DmytroPalahin/apprenticeship-report/commits/main)
[![Built with LuaLaTeX](https://img.shields.io/badge/built%20with-LuaLaTeX-008080?logo=latex&logoColor=white)](https://www.luatex.org/)
![Editions](https://img.shields.io/badge/editions-FR%20%7C%20EN-blue)
![Pages](https://img.shields.io/badge/pages-190-informational)

[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com/)
[![Tooling: MIT](https://img.shields.io/badge/tooling-MIT-blue)](LICENSE)
[![Report: CC BY-NC-ND 4.0](https://img.shields.io/badge/report-CC%20BY--NC--ND%204.0-lightgrey)](LICENSE-CONTENT.md)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-dmytro--palahin-0A66C2)](https://www.linkedin.com/in/dmytro-palahin/)
[![GitHub](https://img.shields.io/badge/GitHub-DmytroPalahin-181717?logo=github&logoColor=white)](https://github.com/DmytroPalahin)

[![Télécharger le rapport - Français](https://img.shields.io/badge/T%C3%A9l%C3%A9charger%20le%20rapport-Fran%C3%A7ais-008080?style=for-the-badge)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-fr.pdf)
[![Download the report - English](https://img.shields.io/badge/Download%20the%20report-English-008080?style=for-the-badge)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-en.pdf)

🇬🇧 English · [🇫🇷 Français](README.fr.md)

</div>

---

## 🖼️ Preview

<table>
  <tr>
    <td><img src="docs/img/preview-1.png" alt="Cover" width="270"></td>
    <td><img src="docs/img/preview-2.png" alt="Opener of the first year" width="270"></td>
    <td><img src="docs/img/preview-3.png" alt="Map of the nineteen missions" width="270"></td>
  </tr>
  <tr>
    <td><img src="docs/img/preview-4.png" alt="A mission with its mission sheet" width="270"></td>
    <td><img src="docs/img/preview-5.png" alt="Architecture diagram of the migration system" width="270"></td>
    <td><img src="docs/img/preview-6.png" alt="End of a mission with its takeaways" width="270"></td>
  </tr>
</table>

<sub>Pages of the French edition. Every diagram is drawn in code and shared by both editions.</sub>

The card shown when a link to the repository is shared is drawn in code too, in the colours of
the cover: [`social-preview.tex`](social-preview/social-preview.tex), 2560 × 1280 px, dark and
light.

<img src="social-preview/social-preview-dark.png" alt="Social preview of the repository, dark theme" width="640">

---

## 📖 What this is

From October 2023 to August 2026 I was an apprentice **Data Engineer / MLOps** in the Data Lab of
Sogécap, the life insurance company of Société Générale Assurances, while studying for the
computer science engineering degree of Sup Galilée (Université Sorbonne Paris Nord). Each
semester ended with an activity report.

This repository consolidates those **six semester reports into one**: the company is presented
once, every mission follows the same structure, and a review closes each mission, each semester,
each year and the whole programme. It exists in French and in English, built from the same
sources.

| | |
| --- | --- |
| 📄&nbsp;**Size** | about 190 pages per edition · 19 missions · 53 figures · 50 tables · 13 code listings |
| 🧭&nbsp;**Structure** | context · three years, two semesters each · synthesis · timeline and skills appendices · glossary · references |
| 🌍&nbsp;**Editions** | French and English, same structure, same labels, same diagrams |
| 🔒&nbsp;**Public by design** | no names outside the acknowledgements, no evaluation sheets, anonymised figures and code only |

---

## 🗺️ Nineteen missions, three threads

| Thread | Missions | Stack |
| --- | --- | --- |
| 🛠️&nbsp;**Tooling the development platform** (browser-based VS Code on JupyterHub, 40+ users) | "Python analytics project" extension · upgrade of VS Code and 35+ in-house extensions · SAS connection in VS Code · Ruff and BasedPyright · secure credentials interface and its evolution · `session-management` and `user-resource-monitoring` extensions | TypeScript · VS Code API · JupyterHub · code-server · SASPy · Flask · Ruff · BasedPyright · psutil |
| 📞&nbsp;**Analysing the callbot** that answers customer calls | Apache Superset dashboard · first performance analysis · full evaluation against the advisors' records: matching without a common identifier, confusion matrix, recommendations | SQL · PostgreSQL JSONB · Apache Superset · Python · pandas · scikit-learn · Matplotlib |
| 🚚&nbsp;**Mastering the data, then migrating from SAS to Python** | Kedro and MLflow · SAS macro language · consistency check between a SAS table and its DataLake copy · automated transfer of 500+ GB to AWS S3 · inventory of 500+ SAS programs · migration system assisted by GitHub Copilot, with its conventions, shared module and two-level tests | Python · pandas · Polars · DuckDB · pytest · AWS S3 · boto3 · Kedro · MLflow · SAS · GitHub Copilot |

---

## 📥 Download

| Edition | Language | Latest release |
| :---: | --- | --- |
| `en` | 🇬🇧 English | [apprenticeship-report-en.pdf](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-en.pdf) |
| `fr` | 🇫🇷 Français | [apprenticeship-report-fr.pdf](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-fr.pdf) |

A click downloads the PDF. Like the buttons at the top of this page, the table serves the files
of the latest release, built by CI from its tag; each release keeps the two editions of its
version. All versions: **[Releases](https://github.com/DmytroPalahin/apprenticeship-report/releases)**

---

## ✨ What the repository itself shows

The report is also an engineering project, and it is built like one.

- **One structure, two editions.** [`src/main.tex`](src/main.tex) lists the parts, chapters and
  missions once; `src/fr/` and `src/en/` fill the same slots. A script fails the build when
  headings, labels, figures, listings or citations differ between the two.
- **A document class in nine small packages**, one per concern (fonts, colours with a theme per
  year, layout, boxes, listings, references, cover), each readable on its own.
- **Diagrams as code.** 51 TikZ diagrams in the fonts and colours of the report, bilingual
  through one macro, reviewable in a diff.
- **Checks instead of proofreading.** Unresolved references, unused glossary entries, overfull
  lines, a missing translation, a name that should not be published: each fails a command,
  locally and in CI.
- **Reproducible builds.** Fonts come from TeX Live, Python tools are pinned in `uv.lock`,
  GitHub Actions by commit and the TeX Live image of CI by digest; Dependabot proposes the
  updates.
- **A protected history.** Every change starts with an issue and arrives through a pull
  request; `main` only takes signed commits whose **CI** check passed, and a release tag is
  never moved. The rules are files of the repository
  ([`.github/rulesets/`](.github/rulesets)), sent to GitHub with `gh`.
- **Sources, not products.** PDFs are built by CI and published as release assets; nothing
  generated is committed.

---

## 🚀 Quick start

Requirements: TeX Live 2025 or later (full scheme, or MacTeX), [uv](https://docs.astral.sh/uv/),
Poppler, `make`.

```bash
git clone https://github.com/DmytroPalahin/apprenticeship-report.git
cd apprenticeship-report

make install     # Python environment of the checks, git hooks
make             # both editions, written to dist/
make check       # everything CI runs
```

Working on one chapter takes a few seconds:

```bash
make draft ONLY=year-2/s1          # one chapter of the French edition
make draft ONLY=year-2/s1 L=en     # the same chapter in English
```

In VS Code, the build task and the button of LaTeX Workshop run the same commands:
[CONTRIBUTING.md](CONTRIBUTING.md#building-from-vs-code).

---

## 🧰 Commands

| Command | What it does |
| --- | --- |
| `make` | builds both editions into `dist/` |
| `make fr`, `make en` | builds one edition |
| `make draft ONLY=year-2/s1` | builds one chapter, outside the repository |
| `make watch` | rebuilds on every save |
| `make lint` | checks the sources: structure, references, style, confidentiality |
| `make verify` | checks the log and the PDF of the last build |
| `make check` | `lint`, `test`, a fresh `build` and `verify`: what CI runs |
| `make links` | requests every URL of the report |
| `make test` | checks the Python scripts: lint, formatting, types, unit tests |
| `make hooks` | installs the pre-commit hooks, then runs them on every file |
| `make stats` | size of the report: missions, figures, listings, words |
| `make preview` | regenerates the page previews of this README |
| `make social` | builds the social preview of the repository, dark and light |
| `make help` | lists the commands and their options |

---

## 🏗️ Project structure

```text
.
├── src/
│   ├── main.tex                        structure of the report, shared by both editions
│   ├── apprenticeship-report-fr.tex    French edition  (selects the language, reads main.tex)
│   ├── apprenticeship-report-en.tex    English edition (selects the language, reads main.tex)
│   ├── .latexmkrc                      LuaLaTeX, biber, makeglossaries
│   ├── common/
│   │   ├── apprenticeship-report.cls   document class
│   │   ├── packages/                   apr-*.sty, one package per concern
│   │   ├── figures/                    TikZ diagrams, bilingual
│   │   ├── img/                        logos, screenshots, charts
│   │   └── bibliography/               references.bib
│   ├── fr/                             French text
│   │   ├── front/ context/ synthesis/ appendices/ glossary/
│   │   └── year-1/ year-2/ year-3/     one folder per semester, one file per mission
│   └── en/                             English text, the same files
├── scripts/                            checks of the sources and of the PDFs (Python)
├── tests/                              unit tests of the scripts
├── docs/                               architecture, authoring guide, previews
├── social-preview/                     card shown when the repository is shared (TikZ, PNG)
├── .github/                            workflows, rulesets of main and of the tags, Dependabot
├── .vscode/                            build tasks and LaTeX Workshop recipes: the editor runs make
├── .editorconfig                       how the editor writes each file type: encoding, line endings, indentation
├── Makefile                            every command, the same locally and in CI
└── pyproject.toml, uv.lock             Python tools and their pinned versions
```

---

## ✅ Quality checks

| Check | What it guarantees |
| --- | --- |
| [`check_structure.py`](scripts/check_structure.py) | every file listed in `main.tex` exists in each edition; both editions have the same headings, labels, figures, listings and citations, in the same order; both glossaries define the same keys |
| [`check_references.py`](scripts/check_references.py) | labels are unique and well named; every reference, citation and glossary key resolves; no bibliography entry, glossary entry, diagram or image is left unused |
| [`check_style.py`](scripts/check_style.py) | no manual layout, no leftover marker; no person's name outside the acknowledgements, no e-mail address, no internal URL |
| [`check_build.py`](scripts/check_build.py) | no undefined reference, missing character or overfull line in the log; metadata, embedded fonts and extractable text in the PDF |
| [`check_links.py`](scripts/check_links.py) | every URL of the bibliography and of the text still answers |
| Ruff, ty, pytest | the scripts themselves: formatted, linted, type-checked, and covered by more than 200 unit tests |
| actionlint, zizmor | the workflows: their syntax, the shell of their steps, their security (permissions, pinned actions and images, no cache in a release build) |
| [`test_rulesets.py`](tests/test_rulesets.py), [`test_workflows.py`](tests/test_workflows.py), [`test_docs.py`](tests/test_docs.py), [`test_editor.py`](tests/test_editor.py) | the repository itself: the check `main` requires is a job of the workflow, every action is pinned to a commit, every link of the documentation opens, each README thanks the people the report thanks, the editor files name targets of the Makefile |

---

## 🤖 CI/CD

| Workflow | When | What |
| --- | --- | --- |
| [Build & Release](.github/workflows/ci.yml) | every pull request, every push to `main` | **Sources and scripts**: the hooks on every file, `make lint`, `make test`; **Build**, once per edition in the TeX Live image: `make build`, `make verify`, the PDF attached to the run; **CI**: one result for the whole run, the check `main` requires |
| | a tag `vX.Y.Z` | the same jobs, then **Release**: a GitHub release with both PDFs and the notes of that version |
| [Links](.github/workflows/links.yml) | the 1st and the 15th of the month | `make links` |
| [Dependabot](.github/dependabot.yml) | the 1st and the 15th of the month | grouped updates of the GitHub Actions, the Python packages and the pre-commit hooks |

`main` is protected by two [rulesets](.github/rulesets): pull requests only, signed commits, a
passing **CI** check on an up-to-date branch; release tags are never moved or deleted.
[CONTRIBUTING.md](CONTRIBUTING.md#-branch-and-tag-rules) describes the rules, the security
settings and the path of a change.

---

## 📚 Documentation

| Document | Content |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | how sources become two checked PDFs, the document class, the design decisions |
| [docs/authoring-guide.md](docs/authoring-guide.md) | structure of a mission, commands of the class, figures, glossary, writing and confidentiality rules |
| [CONTRIBUTING.md](CONTRIBUTING.md) | setup, commands, automation, branch rules, security settings, dependencies, commit messages, releases, troubleshooting |
| [CHANGELOG.md](CHANGELOG.md) | what changed, version by version |

---

## 🔒 Confidentiality

The original semester reports were written for the school and the company; this edition is
public. Colleagues are named by role, and names appear only on the cover and in the
acknowledgements, which this page [repeats](#-acknowledgements). Evaluation sheets, tutors'
remarks and signatures are not reproduced. Organisation charts are redrawn by role. Charts and
figures are those the original reports already presented in an anonymised form, and code
samples are simplified examples without real data, table names or paths. A script enforces the
rule on names at every commit, and a test keeps the people this page thanks those of the
report.

---

## 🙏 Acknowledgements

I would first like to express my sincere gratitude to Mr Taki Eddine Kadiri, my company mentor,
for welcoming me into the team, for his constant support and for the advice he gave me
throughout these three years. Having such a capable mentor was a stroke of luck.

My warm thanks go to Ms Déborah Manenti for her availability, her patience and the precision of
her reviews and of her advice on the projects we carried out together, and to
Mr Yolan Honoré-Rougé for his constant support in my professional development.

I thank the whole Data Lab team for the working atmosphere and for the openness and frankness
that prevail there on every professional matter. Working in such a team is a great source of
satisfaction.

I am deeply grateful to Mr Thierry Hamon, my academic tutor, for his knowledge, his advice and
his attentive supervision during these three years.

Thank you to Ms Saïname Alibay for her help in finding the work-study position, and to the
whole team of the apprentice training centre (CFA).

I thank the lecturers of the engineering programme for the knowledge they passed on to me and
for the fields of computer science they introduced me to, in particular the heads of year,
Ms Gladys Diaz and Mr Carlos Olarte, as well as Ms Céline Rouveirol, Mr John Chaussard,
Ms Sophie Toulouse, Mr Virgile Mogbil, Mr Matthieu Rocher, Mr Joseph Le Roux,
Ms Manel Zarrouk, Mr Lucas Létocart, Mr Marwen Abdennebi, Mr Jaime Arias Almeida,
Mr Jean-Paul Cardinal and Mr David Hébert.

Finally, I thank my lecturers of the integrated preparatory programme (CP2I), in particular
Mr Sébastien Guérif, Mr Julien Ducoulombier, Ms Sylvie Borne, Mr Frédéric Clerc,
Mr Emmanuel Schenck and Mr Olivier Bodini, for the solid foundations they gave me in analysis,
algebra and programming.

<sub>The acknowledgements that open the report, in [English](src/en/front/acknowledgements.tex) and in [French](src/fr/front/acknowledgements.tex).</sub>

---

## 📄 Licence

- The **tooling** (document class, packages, build files, scripts, tests, workflows) is under
  the [MIT licence](LICENSE): reuse it for a report of your own.
- The **report** (text, diagrams, charts, PDFs) is under
  [CC BY-NC-ND 4.0](LICENSE-CONTENT.md).
- Logos and trademarks belong to their owners and appear only to identify the school and the
  company.

---

<div align="center">

**Dmytro Palahin** · Data Engineer / MLOps · Paris, France

[LinkedIn](https://www.linkedin.com/in/dmytro-palahin/) · [GitHub](https://github.com/DmytroPalahin) · [CV](https://github.com/DmytroPalahin/cv-latex)

</div>
