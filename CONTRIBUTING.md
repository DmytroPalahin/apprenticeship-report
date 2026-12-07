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
  will change) and *Cost* (what it takes, what it risks). An error in the report has its own
  [form](./.github/ISSUE_TEMPLATE/report_error.yml).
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
