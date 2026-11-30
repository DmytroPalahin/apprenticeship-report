# 🤝 Contributing

This repository holds a personal report, so most contributions are corrections: a typo, a broken
link, an unclear sentence, a layout problem. This guide says how to build the report, how to
change it without breaking one of the two editions, and which rules the history follows. It is
also the checklist I use myself.

- [Quick start](#-quick-start)
- [Command reference](#-command-reference)
- [Changing the report](#-changing-the-report)
- [Automation](#-automation)
- [Dependencies](#-dependencies)
- [Commit messages](#-commit-messages)
- [Branches and pull requests](#-branches-and-pull-requests)
- [Changelog and releases](#-changelog-and-releases)
- [Troubleshooting](#-troubleshooting)

Related documents: the [authoring guide](./docs/authoring-guide.md) (how the text is written) and
the [architecture](./docs/architecture.md) (how the repository is built).

---

## 🚀 Quick start

### Prerequisites

| Tool | Why | Install (macOS) |
| --- | --- | --- |
| TeX Live 2025 or later, full scheme | LuaLaTeX, latexmk, biber, makeglossaries and the fonts | [MacTeX](https://www.tug.org/mactex/) |
| [uv](https://docs.astral.sh/uv/) | runs the Python checks with the versions of `uv.lock` | `brew install uv` |
| Poppler | `pdfinfo`, `pdftotext`, `pdffonts`, `pdftoppm` | `brew install poppler` |
| make, git | | Xcode command line tools |

No Python installation is needed: uv downloads the version named in `.python-version`.

### First run

```bash
# 1. get the code
git clone https://github.com/DmytroPalahin/apprenticeship-report.git
cd apprenticeship-report

# 2. create the Python environment and install the git hooks
make install

# 3. build both editions (the first build takes a few minutes)
make

# 4. run everything CI runs
make check
```

The PDFs are written to `dist/`. Auxiliary files go to `/tmp/apprenticeship-report-build`, never
into the repository.

---

## 🧰 Command reference

| Command | What it does |
| --- | --- |
| `make` | builds both editions into `dist/` |
| `make fr`, `make en` | builds one edition |
| `make draft ONLY=year-2/s1` | builds one chapter of the French edition in a few seconds (add `L=en` for the English one) |
| `make watch` | rebuilds the French edition on every save (`L=en` for the English one) |
| `make lint` | checks the sources: structure, references, style and confidentiality (no LaTeX needed) |
| `make verify` | checks the log and the PDF of the last build |
| `make check` | `lint`, `test`, a fresh `build` and `verify`: what CI runs |
| `make links` | requests every URL of the report (needs the network) |
| `make test` | lints, formats-checks and tests the Python scripts |
| `make hooks` | runs the pre-commit hooks on every file |
| `make stats` | prints the size of the report: missions, figures, listings, words |
| `make preview` | regenerates the page previews of the README in `docs/img/` |
| `make install` | creates the Python environment and installs the git hooks |
| `make clean` | deletes the build directory |
| `make help` | lists the commands and their options |

| Option | Default | Meaning |
| --- | --- | --- |
| `L=fr` | `fr en` | edition(s) to work on |
| `ONLY=year-2/s1,appendices` | | path prefixes kept by `make draft`, relative to `src/<lang>/` |
| `BUILD_DIR=/path` | `/tmp/apprenticeship-report-build` | where auxiliary files go (an absolute path without spaces) |
| `V=1` | | shows the output of latexmk |
| `MIN_PAGES=100` | | smallest page count `make verify` accepts |
| `MAX_OVERFULL=2` | | widest overfull line, in points, `make verify` accepts |

---

## ✍️ Changing the report

The rules of the text itself (structure of a mission, commands of the class, figures, glossary,
writing and confidentiality rules) are in the [authoring guide](./docs/authoring-guide.md).
The essentials:

1. **Both editions, always.** A change in `src/fr/` has its counterpart in `src/en/`, in the same
   file and at the same place. `make lint` fails when headings, labels, figures, listings or
   citations differ between the two.
2. **Structure in one place.** A new file is listed in `src/main.tex` with `\reportfile{...}`
   and created in both `src/fr/` and `src/en/`.
3. **Diagrams are code.** They live in `src/common/figures/`, use the styles of
   `apr-figures.sty`, and write every word with `\bi{français}{English}`.
4. **Work on a chapter with `make draft`**, then run `make check` before you commit.

### Adding a mission, step by step

```bash
# 1. declare the file in the structure
#    src/main.tex:   \reportfile{year-3/s2/my-mission}

# 2. write it in both languages, from the skeleton of the authoring guide
#    src/fr/year-3/s2/my-mission.tex
#    src/en/year-3/s2/my-mission.tex

# 3. add its diagrams, terms and sources
#    src/common/figures/y3s2-my-mission-architecture.tex
#    src/{fr,en}/glossary/terms.tex, src/common/bibliography/references.bib

# 4. build the chapter, look at the pages
make draft ONLY=year-3/s2
make draft ONLY=year-3/s2 L=en

# 5. check everything
make check
```

---

## 🤖 Automation

The same checks run in three places, each one a safety net for the previous.

| When | What runs | Configured in |
| --- | --- | --- |
| Before every commit, on the staged files | the pre-commit hooks | [.pre-commit-config.yaml](./.pre-commit-config.yaml) |
| On every push to `main` and every pull request | CI: the **Sources and scripts** job (`make lint`, `make test`, `make hooks`) and one **Build** job per edition (`make build`, `make verify`, the PDF as an artifact) | [.github/workflows/ci.yml](./.github/workflows/ci.yml) |
| On a tag `vX.Y.Z` | the jobs of CI, then a GitHub release with both PDFs | [.github/workflows/release.yml](./.github/workflows/release.yml) |
| Twice a month | every URL of the report is requested | [.github/workflows/links.yml](./.github/workflows/links.yml) |
| Every Monday | Dependabot opens pull requests with updates: Python packages, GitHub Actions, hook versions | [.github/dependabot.yml](./.github/dependabot.yml) |

### The pre-commit hooks

| Hook | What it does |
| --- | --- |
| `trailing-whitespace`, `end-of-file-fixer`, `mixed-line-ending` | Remove spaces at the end of lines, make every file end with one newline, keep LF line endings. |
| `check-merge-conflict`, `check-case-conflict` | Stop a commit that contains conflict markers or two file names that differ only by letter case. |
| `check-toml`, `check-yaml` | Stop a commit with a broken TOML or YAML file. |
| `check-added-large-files` | Stops a commit that adds a file larger than 1 MB. |
| `debug-statements`, `detect-private-key` | Stop a commit with a forgotten debugger call or a private key. |
| `check-github-workflows`, `check-dependabot` | Validate the files in `.github/` against the official schemas. |
| `ruff-check`, `ruff-format` | Lint with auto-fix and format the Python scripts. |
| `uv-lock` | Keeps `uv.lock` in step with `pyproject.toml`. |
| `report-sources` | Runs `make lint` when a `.tex`, `.bib`, `.sty` or `.cls` file changes. |

Good to know:

- When a hook fails or changes a file, the commit is not created. Look at the output, stage the
  changed files again and repeat the commit.
- To skip one hook once: `SKIP=report-sources git commit -m "..."`. To skip all of them:
  `git commit --no-verify`. CI still runs them.
- The actions in the workflows are pinned to a full commit hash, with the version in a comment.
  Dependabot updates both.

---

## 📦 Dependencies

- The Python scripts are a uv project without a package (`package = false`): add or remove a
  dependency with `uv add` and `uv remove`; never edit `uv.lock` by hand.
- Commit `pyproject.toml` and `uv.lock` together. CI runs with `UV_LOCKED=1` and fails when they
  disagree.
- LaTeX packages and fonts come from TeX Live; the repository vendors none. CI uses the
  `texlive/texlive` image, which follows the current TeX Live.

---

## 💬 Commit messages

A commit subject starts with **one emoji** for the type of the change, followed by a
[Conventional Commits](https://www.conventionalcommits.org/) subject:

```text
<emoji> <type>(<scope>): <summary in the imperative, lower case, no final period>
```

| Emoji | Type | Use it for | Example |
| --- | --- | --- | --- |
| ✨ | `feat` | new content or a new capability: a chapter, a mission, a diagram, a command of the class, a check | `✨ feat(fr): add the mission on the SAS inventory` |
| 🐛 | `fix` | something wrong: a fact, a broken reference, a layout bug, a bug in a script | `🐛 fix(class): keep the mission card on one page` |
| ⚡ | `perf` | faster or lighter, same result | `⚡ perf(make): reuse the auxiliary files of the last build` |
| ♻️ | `refactor` | restructured sources, same PDF | `♻️ refactor(figures): share the styles of the pipeline diagrams` |
| 📝 | `docs` | README, guides, changelog, this file | `📝 docs(contributing): explain partial builds` |
| ✅ | `test` | tests only | `✅ test(scripts): cover nested braces in the parser` |
| 🎨 | `style` | wording, typography or formatting that changes no meaning | `🎨 style(en): harmonise the spelling of code-server` |
| 👷 | `ci`, `build` | workflows, Makefile, latexmk, dependencies | `👷 ci: upload the LaTeX log when a build fails` |
| 🔧 | `chore` | configuration and housekeeping | `🔧 chore: add editor settings` |
| 🚀 | `chore(release)` | a release commit | `🚀 chore(release): v1.0.0` |
| ⏪ | `revert` | a revert | `⏪ revert: "✨ feat(fr): add ..."` |

Rules:

- One emoji per commit, the same emoji for the same type every time. A breaking change adds 💥
  after it.
- **Scopes** name what changed: `fr`, `en` (text of an edition), `report` (structure,
  `main.tex`), `class`, `figures`, `glossary`, `bibliography`, `scripts`, `make`, `ci`, or the
  document for `docs` (`readme`, `contributing`, `changelog`, `architecture`).
- The text of the report is the product of this repository: a new mission is a `feat`, a
  corrected figure is a `fix`. `docs` is for the documentation *about* the repository.
- **One logical change per commit.** A new mission, its English version and an unrelated fix of
  the class are three commits. A commit builds on its own.
- The subject says what the commit does, in at most 72 characters. The body, when there is one,
  says why, and what a reader of the diff could not guess.
- Never rewrite published history to fix a message.

---

## 🌿 Branches and pull requests

- `main` always builds; it is what the releases are cut from.
- Work on a branch named after its purpose: `feat/english-edition`, `fix/callbot-figures`,
  `docs/readme-preview`.
- Open a pull request to `main`. It is merged when CI is green: the sources pass `make lint`,
  both editions build, and `make verify` accepts their logs and PDFs. Each build job attaches
  its PDF to the run, so the result can be read before merging.

---

## 📓 Changelog and releases

[CHANGELOG.md](./CHANGELOG.md) records what changes for a reader of the report or a user of the
repository. Add a line under `Unreleased` with your change.

Versions follow `vMAJOR.MINOR.PATCH`: a new part or a restructuring is a major version, a new
mission or a new capability of the tooling a minor one, corrections a patch.

To publish a release:

```bash
# 1. move the Unreleased entries into a new section "## [v1.1.0] - YYYY-MM-DD" of CHANGELOG.md
# 2. commit
git commit -am "🚀 chore(release): v1.1.0"

# 3. tag and push
git tag v1.1.0
git push origin main --tags
# -> GitHub Actions builds and checks both editions, then publishes the release with the PDFs
```

The download buttons of the README point to the latest release: nothing else has to be updated.

---

## 🩹 Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `biber: extracting arm64 binary with lipo failed` | macOS: the biber of TeX Live cannot unpack itself with recent Xcode tools. Building through `make` or `latexmk` from `src/` works around it automatically (see `src/.latexmkrc`). |
| `error: ... did not compile` | The first lines of the LaTeX error are printed; the full log is at the path shown. `make fr V=1` shows the whole output of latexmk. |
| A change is not picked up, or an old error comes back | `make clean`, then build again. |
| `Font ... not found` | The TeX Live installation is not the full scheme: `tlmgr install sourceserif inter jetbrainsmono-otf fontawesome5`, or install MacTeX. |
| `make verify` reports an overfull line | The log line gives the file and the source lines. Rephrase, allow a break, or shorten the code line. |
| `make lint` reports a difference between the editions | The message gives both file positions: the same heading, label, figure or citation must appear at the same place in `src/fr/` and `src/en/`. |
| `uv` complains that the lockfile is out of date | `uv lock`, then commit `uv.lock`. |
