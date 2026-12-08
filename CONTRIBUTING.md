# 🤝 Contributing

This repository holds a personal report, so most contributions are corrections: a typo, a broken
link, an unclear sentence, a layout problem. This guide says how to build the report, how to
change it without breaking one of the two editions, and which rules the history follows. It is
also the checklist I use myself.

- [Quick start](#-quick-start)
- [Command reference](#-command-reference)
- [Changing the report](#%EF%B8%8F-changing-the-report)
- [Automation](#-automation)
- [Branch and tag rules](#-branch-and-tag-rules)
- [Security settings](#-security-settings)
- [Dependencies](#-dependencies)
- [Commit messages](#-commit-messages)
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
| `make draft FILE=src/en/year-2/s1/<file>.tex` | builds the chapter of one file: the edition and the path are read from its name |
| `make watch` | rebuilds the French edition on every save (`L=en` for the English one) |
| `make lint` | checks the sources: structure, references, style and confidentiality (no LaTeX needed) |
| `make verify` | checks the log and the PDF of the last build |
| `make check` | `lint`, `test`, a fresh `build` and `verify`: what CI runs |
| `make links` | requests every URL of the report (needs the network) |
| `make test` | checks the Python scripts: lint, formatting, types and unit tests |
| `make hooks` | installs the pre-commit hooks, then runs them on every file |
| `make stats` | prints the size of the report: missions, figures, listings, words |
| `make preview` | regenerates the page previews of the README in `docs/img/` |
| `make social` | builds the social preview of the repository in `social-preview/` |
| `make install` | creates the Python environment and installs the git hooks |
| `make clean` | deletes the build directory |
| `make help` | lists the commands and their options |

| Option | Default | Meaning |
| --- | --- | --- |
| `L=fr` | `fr en` | edition(s) to work on |
| `ONLY=year-2/s1,appendices` | | path prefixes kept by `make draft`, relative to `src/<lang>/` |
| `FILE=src/fr/year-2/s1/<file>.tex` | | one content file, for `make draft` and `make watch`: sets `L` and `ONLY` |
| `BUILD_DIR=/path` | `/tmp/apprenticeship-report-build` | where auxiliary files go (an absolute path without spaces) |
| `V=1` | | shows the output of latexmk |
| `MIN_PAGES=100` | | smallest page count `make verify` accepts |
| `MAX_OVERFULL=2` | | widest overfull line, in points, `make verify` accepts |
| `THEME=dark` | `dark light` | theme(s) of the social preview |

### README previews and social preview

```bash
make fr && make preview    # the pages shown in the READMEs: docs/img/preview-*.png
make social                # the social preview of the repository, dark and light
make social THEME=dark     # one theme
```

- `make preview` renders the pages `PREVIEW_PAGES` of the French edition of `dist/`: update the
  page numbers when the pagination moves.
- The social preview is the image shown when a link to the repository is shared. One source,
  [`social-preview/social-preview.tex`](./social-preview/social-preview.tex), in the colours and
  the font of the cover: the texts are at the top of the file, the technologies in the two
  `\matrix` blocks, the build commands at the end. It needs pdfLaTeX, which TeX Live provides
  next to LuaLaTeX.
- Output: `social-preview/social-preview-dark.png` and `social-preview-light.png`,
  2560 × 1280 px (twice the 1280 × 640 px GitHub recommends), under the 1 MB GitHub accepts.
- The image is uploaded by hand, GitHub has no API for it: **Settings > General > Social
  preview > Edit > Upload an image**.

### Building from VS Code

Three files of [`.vscode/`](./.vscode) make the editor build the way the terminal does:
everything they start is a `make` command of the table above.

| In the editor | What runs |
| --- | --- |
| **Terminal > Run Build Task** (`⇧⌘B` on macOS, `Ctrl+Shift+B` elsewhere) | `make fr`, the default build task |
| **Terminal > Run Task** | the other tasks: the English edition, both editions, the draft of the open file (`make draft FILE=...`), `make lint`, `make check`, `make social` |
| **Build LaTeX project** of LaTeX Workshop (the ▶ button) | `make fr`; the two other recipes build the English edition or both |
| **View LaTeX PDF** of LaTeX Workshop | `dist/apprenticeship-report-fr.pdf` |

- The draft of the open file prints the path of its PDF, which is outside the repository.
- LaTeX Workshop does not build on save here: a full edition takes minutes. Left to its own
  recipes, the extension compiles `src/main.tex`, which is only read by the root file of an
  edition, and a recipe that passes `-pdf` to latexmk runs pdfLaTeX instead of the LuaLaTeX
  of `src/.latexmkrc`: both fail.
- The extension reads the PDF in `dist/` and the auxiliary files of `make fr` in the build
  directory: its viewer follows the French edition. Open `dist/apprenticeship-report-en.pdf`
  from the explorer for the English one.
- LaTeX files are not formatted on save, on paste or while typing: a formatter realigns the
  tables and the TikZ matrices that are aligned by hand.
- `.gitignore` keeps the rest of `.vscode/` out of the repository: personal settings stay
  personal.

### Editor settings

[`.editorconfig`](.editorconfig) tells the editor how each kind of file is written, so that a
file is already right when it is saved and the hooks have nothing to repair:

| Files | Indentation |
| --- | --- |
| `Makefile` | a tab |
| `.py`, `.toml`, `src/.latexmkrc`, the rulesets (`.json`) | four spaces |
| `.tex`, `.sty`, `.cls`, `.bib`, `.yml`, `.md`, `build.sh`, the files of `.vscode/` | two spaces |

- Every text file is UTF-8 with `LF` line endings, ends with one newline and has no space at
  the end of a line (in Markdown, two spaces are a line break and stay).
- The file is that of my template, the same in every project of mine: its general sections
  also name file types this repository does not hold. Its `apprenticeship-report` section,
  below them, holds what differs here: four spaces in the rulesets.
- It sets what the Tab key inserts and what the editor does when it saves; it does not
  re-indent the lines that exist. Lines aligned by hand, such as a TikZ matrix or the
  continuation lines of a recipe in the `Makefile`, stay as they are.
- GitHub, the JetBrains editors and Neovim read it on their own; VS Code needs the
  [EditorConfig extension](https://marketplace.visualstudio.com/items?itemName=EditorConfig.EditorConfig),
  one of the recommendations of `.vscode/extensions.json`.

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

The checks of the repository run in three places, each one a safety net for the one before.

| When | What runs | Configured in |
| --- | --- | --- |
| Before each commit, on the files of the commit | the [pre-commit hooks](#the-pre-commit-hooks), once `make install` has installed them | [`.pre-commit-config.yaml`](./.pre-commit-config.yaml) |
| On every pull request and every push to `main` | **Sources and scripts**: the hooks on every file, `make lint`, `make test`; **Build FR** and **Build EN**: `make build`, `make verify`, the PDF attached to the run; **CI**: one result for the whole run, [required to merge](#-branch-and-tag-rules) | [`ci.yml`](./.github/workflows/ci.yml) |
| On a version tag (`v*.*.*`) | the same jobs and, once they all passed, **Release**: both PDFs and the notes of `CHANGELOG.md` | [`ci.yml`](./.github/workflows/ci.yml) |
| On the 1st and the 15th of the month | every URL of the report is requested | [`links.yml`](./.github/workflows/links.yml) |
| On the 1st and the 15th of the month | Dependabot: pull requests for the GitHub Actions, the Python packages and the hooks | [`dependabot.yml`](./.github/dependabot.yml) |

- The local commands repeat CI: `make hooks`, `make lint` and `make test` the Sources and
  scripts job, `make build` and `make verify` the build jobs, `make links` the link check.
  `make check` runs them all except the hooks and the links.
- Every action of the workflows is pinned to a commit hash, with its version in a comment
  (`uses: actions/checkout@<hash> # v7.0.1`): a tag can be moved to other code, a commit cannot.
  `make test` checks it, and GitHub refuses a run that calls an action by tag
  ([Security settings](#-security-settings)).
- The workflows are checked like the code: actionlint and zizmor are two of the hooks. A mistake
  in the Release job, which only runs on a tag, shows before the tag.
- The link check is not part of CI on purpose: a site that is down for an hour must not block a
  pull request.
- A run that fails sends an email; the **Actions** tab of GitHub shows the failing step and its
  output. When a build fails, its LaTeX log is attached to the run.
- Each workflow can also be started by hand from the **Actions** tab.

### The pre-commit hooks

| Hook | What it does |
| --- | --- |
| `check-yaml`, `check-toml`, `check-json` | Stop a commit with a broken YAML, TOML or JSON file: the workflows, `pyproject.toml`, the rulesets. |
| `check-merge-conflict`, `check-case-conflict` | Stop a commit that contains conflict markers, or two file names that differ only by letter case. |
| `check-added-large-files` | Stops a commit that adds a file larger than 1 MB. |
| `detect-private-key`, `debug-statements` | Stop a commit with a private key or a forgotten debugger call. |
| `mixed-line-ending`, `end-of-file-fixer`, `trailing-whitespace` | Keep LF line endings, make every file end with one newline, remove spaces at the end of lines. |
| `actionlint` | Reads the workflows: their syntax, their expressions, and the shell of their `run` steps, with shellcheck. |
| `ruff-check`, `ruff-format` | Lint the Python scripts, fix what is safe to fix, and format them. |
| `ty` | Checks the types of the scripts and of their tests. |
| `pytest` | Runs the unit tests when a script, a test, a workflow, a ruleset, the `Makefile`, an editor file of `.vscode/`, `.gitignore` or a Markdown file changes. |
| `zizmor` | Audits the security of the workflows, of `dependabot.yml` and of the hook file: permissions, actions that are not pinned, untrusted text that reaches a script. |
| `report-sources` | Runs `make lint` when a `.tex`, `.bib`, `.sty` or `.cls` file changes. |

Good to know:

- When a hook fails or changes a file, the commit is not created. Look at the output, stage the
  changed files again and repeat the commit.
- To skip one hook once: `SKIP=report-sources git commit -m "..."`. To skip all of them:
  `git commit --no-verify`. CI still runs them.
- Ruff, ty, pytest, zizmor and shellcheck come from `uv.lock`: a commit, `make` and CI use the
  same versions. actionlint and the general hooks have their own `rev` in the hook file;
  Dependabot updates it.
- In CI, zizmor gets the token of the run and also asks GitHub whether a pinned action has a
  known vulnerability, and whether its commit hash belongs to the repository of the action.
  Dependabot alerts do not cover an action pinned by hash: this check does.

---

## 🔒 Branch and tag rules

Two [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-other-features-in-your-repository/managing-rulesets/about-rulesets)
of GitHub protect the repository. The files of [`.github/rulesets/`](./.github/rulesets) are the
reference; GitHub holds a copy of each.

| Ruleset | Applies to | What it enforces |
| --- | --- | --- |
| [`main.json`](./.github/rulesets/main.json) | `main` | a change arrives through a pull request whose **CI** check passed, on a branch up to date with `main`; its commits are [signed](#signed-commits); no force push, no deletion |
| [`release-tags.json`](./.github/rulesets/release-tags.json) | the tags `v*` | a release tag is never moved or deleted |

### The path of a change

A change takes the same path, whoever makes it: an issue says why, a branch holds the commits, a
pull request runs the checks.

```bash
gh issue create                              # 1. the issue: why, the proposal, the cost
git switch -c fix/callbot-figures            # 2. a branch, named <type>/<what>
git commit -m "🐛 fix(figures): ..."          #    one logical change per commit
git push -u origin fix/callbot-figures       # 3. the branch on GitHub
gh pr create --fill                          # 4. the pull request: CI starts
gh pr merge --merge --delete-branch          # 5. once CI is green: merge, delete the branch
git switch main && git pull                  # 6. main, with the merge
```

- **The issue** comes first, also for my own changes: it keeps the reason of a change apart
  from its diff. Its body has three parts: *Why* (what is wrong or missing), *Proposal* (what
  will change) and *Cost* (what it takes, what it risks): the
  [form](./.github/ISSUE_TEMPLATE/change.yml) "Change to the repository" asks for them. An error
  in the report has its own [form](./.github/ISSUE_TEMPLATE/report_error.yml).
- **The branch** is named after the type of its commits and its purpose: `feat/english-edition`,
  `fix/callbot-figures`, `docs/readme-preview`, `ci/protect-main`, `release/v1.1.0`.
- **The pull request** says what changes, what the tools found and which checks ran; the line
  `Closes #12` closes the issue when the pull request is merged. Each build job attaches its PDF
  to the run, so the result can be read before merging.
- `git push` to `main` is refused, for the owner too: a commit made on `main` by mistake moves
  to a branch with `git switch -c <branch>`.
- **CI** is the last job of [`ci.yml`](./.github/workflows/ci.yml): it passes when every other
  job of the run passed, and it is the only required check. The other jobs can be renamed or
  split freely; `make test` checks that the ruleset and the workflow still name the same job,
  and that the workflow runs on every pull request.
- **CI** must be reported by GitHub Actions (`integration_id` 15368, in the file, is its
  application): a status of the same name sent by another tool does not count.
- The branch of a pull request must hold the last commit of `main`: **CI** has then checked
  exactly what the merge gives. When `main` moved in the meantime, `gh pr update-branch` or the
  button **Update branch** merges `main` into the branch, and CI runs again.
- No approving review is required: the repository has one maintainer, and GitHub does not let
  the author of a pull request approve it. The checks take the place of the review.
- The owner can merge a pull request before its checks pass (bypass "for pull requests only"):
  for an emergency, not as a habit.
- A merge commit keeps the commits of the branch, "Squash and merge" makes one of them. "Rebase
  and merge" is switched off: GitHub cannot sign the commits it rewrites.
- GitHub deletes the branch of a merged pull request (setting **Automatically delete head
  branches**).
- A release tag that points to the wrong commit is not moved: the fix gets the next `PATCH`
  version.

### Changing a rule

Edit the file, merge it, then send it to GitHub:

```bash
# the id of each ruleset
gh api repos/DmytroPalahin/apprenticeship-report/rulesets --jq '.[] | "\(.id) \(.name)"'
# update one
gh api -X PUT repos/DmytroPalahin/apprenticeship-report/rulesets/<id> --input .github/rulesets/main.json
# create it (a new repository)
gh api -X POST repos/DmytroPalahin/apprenticeship-report/rulesets --input .github/rulesets/main.json
```

To check that GitHub still holds the rules of a file (`jq`: `brew install jq`):

```bash
# the copy of GitHub against the file: no output when they agree
gh api repos/DmytroPalahin/apprenticeship-report/rulesets/<id> --jq '{name, target, enforcement, conditions, bypass_actors, rules}' | jq -S . | diff - <(jq -S . .github/rulesets/main.json)
```

- GitHub writes every option of a rule in its copy, the ones a file leaves out too, with their
  default value. The files therefore list them all: a line of the comparison is then a real
  difference.
- The merge methods and the deletion of merged branches are settings of the repository, kept on
  GitHub only:

```bash
# read them
gh api repos/DmytroPalahin/apprenticeship-report --jq '{allow_merge_commit, allow_squash_merge, allow_rebase_merge, delete_branch_on_merge}'
# set them (a new repository)
gh api -X PATCH repos/DmytroPalahin/apprenticeship-report -F allow_rebase_merge=false -F delete_branch_on_merge=true
```

### Signed commits

`main` only takes signed commits, which GitHub shows as **Verified**. Anyone can write a name
and an email in a commit; a signature proves that the commit comes from the holder of a key.

```bash
gpg --list-secret-keys --keyid-format=long     # 1. the key: its id follows the "/" of the line "sec"
git config --global user.signingkey <key id>   # 2. git signs with this key
git config --global commit.gpgsign true        # 3. every commit is signed, without -S
gpg --armor --export <key id>                  # 4. the public key, to add on GitHub: Settings > SSH and GPG keys
git log --format='%h %G? %s' -5                # 5. check: G is a valid signature, N is none
```

- Steps 1 to 4 are done once per machine. Without a key yet, GitHub explains how to
  [create one](https://docs.github.com/en/authentication/managing-commit-signature-verification/generating-a-new-gpg-key);
  an SSH key can sign as well (`gpg.format ssh`).
- The email of the key, the `user.email` of git and a verified email of the GitHub account must
  be the same: otherwise GitHub shows **Unverified**, and the pull request cannot be merged.
- GitHub signs the commits it makes itself: the merge commit of a pull request, a "Squash and
  merge", the commits of Dependabot. Step 5 shows `E` for them, since the key of GitHub is not
  on the machine; on GitHub they are **Verified**.
- The release tags are not signed: their ruleset protects them.

---

## 🔐 Security settings

Six settings of GitHub complete the rulesets. They are kept on GitHub only, not in a file: this
table is their reference.

| Setting | What it does | Where, in **Settings** |
| --- | --- | --- |
| Secret scanning | GitHub reads the repository, its history included, and opens an alert for each token or key it recognises | **Advanced Security > Secret Protection** |
| Push protection | a `git push` that carries such a secret is refused; the message gives the commit, the file and the line | **Advanced Security > Secret Protection > Push protection** |
| Dependabot security updates | a pull request as soon as a dependency has a known vulnerability, without waiting for the next scheduled update | **Advanced Security > Dependabot security updates** |
| Require actions to be pinned to a full-length commit SHA | GitHub refuses a run whose workflow calls an action by tag or by branch | **Actions > General > Actions permissions** |
| Workflow permissions: Read repository contents and packages permissions | the token of a run can only read the repository, unless a job asks for more: `contents: write`, in the job that publishes a release only | **Actions > General > Workflow permissions** |
| Allow GitHub Actions to create and approve pull requests: off | no workflow can open a pull request or approve one | **Actions > General > Workflow permissions** |

- All six are free for a public repository. The security updates need **Dependabot alerts**, on
  as well.
- The `detect-private-key` hook only knows private keys; secret scanning and push protection
  know the tokens of many services (GitHub, cloud providers, package registries).
- A refused push never reached GitHub: remove the secret from the file,
  `git commit --amend --all` when it is in the last commit, then push again. A secret named by
  an alert is already public: revoke it at its service first, then remove it.
- The rule on pinned actions repeats on GitHub what `make test` checks before the push.
- Each workflow also declares its permissions itself (`permissions: {}` at the top of the file,
  then what each job needs): the setting of GitHub is the safety net for a workflow that would
  not.
- The repository stores no secret: the workflows only use the token of their run, which expires
  when the job ends.
- A pull request from a fork gets a read-only token, whatever its workflow asks for. The first
  pull request of a new contributor waits for an approval before its workflow runs: the default
  of GitHub (**Actions > General**).

To read them, and to apply them to a new repository:

```bash
# secret scanning, push protection, security updates
gh api repos/DmytroPalahin/apprenticeship-report --jq .security_and_analysis
# sha_pinning_required
gh api repos/DmytroPalahin/apprenticeship-report/actions/permissions
# the token of the workflows, pull requests by GitHub Actions
gh api repos/DmytroPalahin/apprenticeship-report/actions/permissions/workflow

# Dependabot alerts, then Dependabot security updates
gh api -X PUT repos/DmytroPalahin/apprenticeship-report/vulnerability-alerts
gh api -X PUT repos/DmytroPalahin/apprenticeship-report/automated-security-fixes
# secret scanning and push protection
gh api -X PATCH repos/DmytroPalahin/apprenticeship-report -f "security_and_analysis[secret_scanning][status]=enabled" -f "security_and_analysis[secret_scanning_push_protection][status]=enabled"
# actions pinned to a commit, read-only token, no pull request by a workflow
gh api -X PUT repos/DmytroPalahin/apprenticeship-report/actions/permissions -F enabled=true -f allowed_actions=all -F sha_pinning_required=true
gh api -X PUT repos/DmytroPalahin/apprenticeship-report/actions/permissions/workflow -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false
```

---

## 📦 Dependencies

The repository depends on four kinds of things, each pinned and updated in its own place.

| Kind | What | Pinned in | Updated with |
| --- | --- | --- | --- |
| TeX | LuaLaTeX, latexmk, biber, makeglossaries, the packages and the fonts | the TeX distribution of the machine; in CI, the `texlive/texlive` image, pinned to a digest in `ci.yml` | `sudo tlmgr update --self --all` (TeX Live, MacTeX); the digest of the image by hand, see below |
| Tools | Poppler (`pdfinfo`, `pdftotext`, `pdffonts`, `pdftoppm`) and uv; in CI, also the GitHub CLI (`gh`), which publishes the release | Homebrew on the machine; in CI, `apt`, `setup-uv` and, for `gh`, the image of the runner | `brew upgrade poppler uv`; GitHub updates the image of the runner |
| Python packages | the `dev` tools: Ruff, ty, pytest, pre-commit, zizmor, shellcheck (the scripts themselves only use the standard library) | `pyproject.toml` (lowest versions) and `uv.lock` (exact versions) | `uv lock --upgrade`, or Dependabot |
| GitHub Actions and hooks | the actions of the workflows, the general pre-commit hooks, actionlint | the workflows (a commit hash, with the version in a comment), the `rev` of `.pre-commit-config.yaml` | Dependabot; `uv run pre-commit autoupdate` for the hooks |

- The Python scripts are a uv project without a package (`package = false`). Add or remove a
  tool with `uv add --dev <package>` or `uv remove --dev <package>`: uv writes `pyproject.toml`
  and `uv.lock`. Never edit `uv.lock` by hand.
- Commit `pyproject.toml`, `uv.lock` and `.python-version` together: a change of one without
  the others gives a different environment on another machine.
- CI sets `UV_LOCKED=1`: uv uses exactly the versions of `uv.lock`, and fails when the file no
  longer matches `pyproject.toml` (`uv lock --check` tells the same locally).
- LaTeX packages and fonts come from TeX Live; the repository vendors none. A missing package
  stops the build with ``! LaTeX Error: File `tcolorbox.sty' not found``: install it with
  `sudo tlmgr install tcolorbox`, or install the full scheme.
- The TeX Live image of CI is pinned to a digest, like the actions to a commit: `latest` is
  rebuilt every week, and the same sources must give the same PDF. Dependabot does not update
  the image of a job. To move to a newer TeX Live, read the digest of `latest`, write it in
  [`ci.yml`](./.github/workflows/ci.yml) with its date, and open a pull request: its build jobs
  tell whether the report still passes with the new image.

  ```bash
  curl -fsS https://hub.docker.com/v2/repositories/texlive/texlive/tags/latest | jq -r '"\(.digest) \(.tag_last_pushed)"'
  ```

- Dependabot opens one pull request per group on the 1st and the 15th of the month, and at once
  when `dependabot.yml` itself changes on `main`. It proposes a version once it is 7 days old
  (`cooldown`): a compromised release is usually withdrawn sooner. A dependency with a known
  vulnerability does not wait, for these dates or for that week
  ([Security settings](#-security-settings)). Its commits follow the
  [convention](#-commit-messages): `👷 build(deps): bump …`. CI checks it like any other change;
  merge it once its checks are green.
- To update now, without waiting for Dependabot: `uv lock --upgrade`, then `make test`, then
  commit `uv.lock` (`👷 build(deps): upgrade the Python packages`).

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
  `main.tex`), `class`, `figures`, `glossary`, `bibliography`, `scripts`, `make`, `ci`,
  `social-preview`, or the
  document for `docs` (`readme`, `contributing`, `changelog`, `architecture`).
- The text of the report is the product of this repository: a new mission is a `feat`, a
  corrected figure is a `fix`. `docs` is for the documentation *about* the repository.
- **One logical change per commit.** A new mission, its English version and an unrelated fix of
  the class are three commits. A commit builds on its own.
- The subject says what the commit does, in at most 72 characters. The body, when there is one,
  says why, and what a reader of the diff could not guess.
- Never rewrite published history to fix a message.

---

## 📓 Changelog and releases

[CHANGELOG.md](./CHANGELOG.md) lists what changes for a reader of the report or a user of the
repository: the content of the report, the commands and checks, the layout of the repository.
Its format is [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

- With each change, add a line under `## [Unreleased]`, in the group that fits: `Added`,
  `Changed`, `Fixed` (or `Removed`).
- Write the line for someone who did not follow the work: what changed and why, in a sentence.
  The commits keep the details.

### Versions

Versions follow `vMAJOR.MINOR.PATCH`: `MAJOR` for a new part or a restructuring of the report,
`MINOR` for a new mission or a new capability of the tooling, `PATCH` for corrections.

### Make a release

```bash
# 1. both editions build and pass every check
make check && make links
# 2. on a branch: in CHANGELOG.md, rename "## [Unreleased]" to "## [vX.Y.Z] - YYYY-MM-DD"
#    and open a new, empty "## [Unreleased]" above it
git switch -c release/vX.Y.Z
git add CHANGELOG.md
git commit -m "🚀 chore(release): vX.Y.Z"
git push -u origin release/vX.Y.Z
# 3. the pull request; once CI is green, merge it
gh pr create --fill
gh pr merge --merge --delete-branch
# 4. tag the merge commit on main and push the tag
git switch main && git pull
git tag vX.Y.Z
git push origin vX.Y.Z
# -> GitHub Actions builds both editions and publishes the release
```

- The notes of the release are the section of `CHANGELOG.md` whose heading matches the tag
  exactly (`## [v1.0.0] - 2026-12-07` for `v1.0.0`); without one, the release only links to the
  file.
- The Release job publishes with `gh release create`, the GitHub CLI of the runner: no
  third-party action runs in the only job that can write. It stops when the tag is not on
  GitHub or when a PDF is missing; it uploads both files to a draft, then publishes it, so a
  failed upload leaves no release. A release that exists is not overwritten.
- The release holds `apprenticeship-report-fr.pdf` and `apprenticeship-report-en.pdf`, under
  the same names from one release to the next: the download buttons of the READMEs point to
  `releases/latest/download/...` and always give the newest edition.
- A release tag cannot be moved or deleted afterwards
  ([ruleset](#-branch-and-tag-rules)): check `git log -1` before `git tag`.
- A change that touches no page of the report (documentation, tooling) can wait in
  `[Unreleased]` for the next release.
- When the layout of the report changed, `make preview` regenerates the pages shown in the
  READMEs (`docs/img/`).

---

## 🩹 Troubleshooting

### The report and its checks

| Symptom | Cause and fix |
| --- | --- |
| `biber: extracting arm64 binary with lipo failed` | macOS: the biber of TeX Live cannot unpack itself with recent Xcode tools. Building through `make` or `latexmk` from `src/` works around it automatically (see `src/.latexmkrc`). |
| `error: ... did not compile` | The first lines of the LaTeX error are printed; the full log is at the path shown. `make fr V=1` shows the whole output of latexmk. |
| A change is not picked up, or an old error comes back | `make clean`, then build again. |
| VS Code: `Recipe terminated with error`, `Undefined control sequence` at `\documentclass` of `main.tex` | LaTeX Workshop compiled `src/main.tex` with a recipe of its own. Open the root of the repository as the folder, so that `.vscode/settings.json` applies: see [Building from VS Code](#building-from-vs-code). |
| The Tab key inserts the wrong indentation (four spaces in a `.tex`, two in `pyproject.toml`) | The editor does not read [`.editorconfig`](.editorconfig): in VS Code, install the EditorConfig extension ([Editor settings](#editor-settings)). |
| `Font ... not found` | The TeX Live installation is not the full scheme: `tlmgr install sourceserif inter jetbrainsmono-otf fontawesome5`, or install MacTeX. |
| `make verify` reports an overfull line | The log line gives the file and the source lines. Rephrase, allow a break, or shorten the code line. |
| `make lint` reports a difference between the editions | The message gives both file positions: the same heading, label, figure or citation must appear at the same place in `src/fr/` and `src/en/`. |
| `uv` complains that the lockfile is out of date | `uv lock`, then commit `uv.lock`. |

### GitHub

| Symptom | Cause and fix |
| --- | --- |
| `git push` is refused: `GH013: Repository rule violations found for refs/heads/main` | `main` only changes through a pull request ([Branch and tag rules](#-branch-and-tag-rules)). `git switch -c <branch>` takes the commits along; push that branch and open the pull request. |
| `git push` is refused, and the message names a secret with its `commit` and its `path` | Push protection found a token or a key in the commits ([Security settings](#-security-settings)); nothing reached GitHub. Remove it from the file, then `git commit --amend --all` when it is in the last commit, and push again. |
| A pull request waits on `CI`: "Expected — Waiting for status to be reported" | No job named `CI` reported: `ci.yml` did not run on the pull request (a `paths` filter under `pull_request`), or the job was renamed. `uv run pytest -k rulesets` names the problem. |
| `make test` fails: `... is pinned to 'v8', not to a commit hash` | An action was added or updated by tag: write its commit hash and keep the version in a comment. `gh api repos/<owner>/<action>/commits/<tag> --jq .sha` gives the hash. On GitHub, a run with such an action is refused. |
| A pull request cannot be merged: "This branch is out-of-date with the base branch" | `main` received a commit after the branch was created: `gh pr update-branch` (or the button **Update branch**), then wait for `CI` again. With several pull requests of Dependabot open, merge one, update the next, and so on. |
| A pull request cannot be merged: "Commits must have verified signatures" | A commit of the branch is not signed, or GitHub does not know its key ([Signed commits](#signed-commits)): sign the commits again (`git rebase --exec 'git commit --amend --no-edit -S' main`, then `git push --force-with-lease`), or use "Squash and merge", which GitHub signs. |
| The **Release** job failed: the tag is on GitHub, without a release | The tag is not moved, and a fix of the workflow does not reach it: the run of a tag reads the workflow of its commit. After a network error, **Re-run failed jobs** is enough. Otherwise publish by hand, from the files of the run (kept 30 days): `gh run download <run-id> --dir dist`, write the notes in `notes.md`, then `gh release create vX.Y.Z dist/*/*.pdf --title "Apprenticeship report vX.Y.Z" --notes-file notes.md --verify-tag`. |
| A release only says "See CHANGELOG.md" | No section of `CHANGELOG.md` matches the tag: the heading must be `## [vX.Y.Z] - ...` with the exact tag. Copy the section into the notes of the release on GitHub (**Edit release**). |
| A download button of the README gives a 404 | No release is published yet, or an edition was renamed: the release must hold `apprenticeship-report-fr.pdf` and `apprenticeship-report-en.pdf`. `make test` checks that the buttons name an edition of `src/`. |
| The link check no longer runs | GitHub pauses a scheduled workflow after 60 days without activity in the repository: switch it on again in the **Actions** tab, or with `gh workflow enable links.yml`. |
