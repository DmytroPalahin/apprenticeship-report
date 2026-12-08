# Local shortcuts for building and checking the report: run `make help`.
#
# make only wraps latexmk and the Python scripts of scripts/, and runs the checks of
# .github/workflows/ci.yml, so that a change is verified the same way locally and in CI.
#
#   make fr                       one edition instead of both
#   make draft ONLY=year-2/s1     one chapter, in a few seconds

# Editions, by language. L is what build, draft, verify, lint, stats and watch work on.
L         ?= fr en
EDITION    = apprenticeship-report

# Auxiliary files and test builds are kept outside the repository; only the finished
# PDFs are copied to DIST_DIR (which git ignores: releases publish the PDFs).
BUILD_DIR ?= /tmp/apprenticeship-report-build
DIST_DIR  ?= dist

# Partial build: path prefixes of the content files to keep, relative to src/<lang>/.
ONLY      ?=

# Partial build of one file, named as an editor knows it: FILE=src/fr/year-2/s1/<file>.tex
# is L=fr ONLY=year-2/s1/<file> (draft, watch).
FILE      ?=

# What `make verify` requires of a full build: page count, widest overfull line (pt),
# and text that must be extractable from the PDF.
MIN_PAGES    ?= 100
MAX_OVERFULL ?= 2
EXPECT       ?= "Dmytro Palahin" "Sup Galilée" "Sogécap"

LATEXMK ?= latexmk
V       ?=

# Python scripts (scripts/): uv runs them in the environment of pyproject.toml, with the
# versions of uv.lock (created in .venv on the first run).
UV      ?= uv

# README previews: pages of the French edition to render (cover, a part opener, the map of
# the missions, a mission sheet, a diagram, a mission review) and their resolution. Update
# the page numbers when the pagination moves.
PREVIEW_DIR   ?= docs/img
PREVIEW_PAGES ?= 1 23 21 64 140 109
PREVIEW_DPI   ?= 90

# Social preview of the repository (social-preview/): themes to build.
THEME         ?= dark light

ifneq ($(filter /%,$(BUILD_DIR)),$(BUILD_DIR))
$(error BUILD_DIR must be one absolute path without spaces, got '$(BUILD_DIR)')
endif

ifneq ($(FILE),)
FILE_PATH := $(patsubst src/%,%,$(FILE))
FILE_LANG := $(firstword $(subst /, ,$(FILE_PATH)))
ifeq ($(filter $(L),$(FILE_LANG)),)
$(error FILE must be a content file of an edition (src/<lang>/...), got '$(FILE)')
endif
override L    := $(FILE_LANG)
override ONLY := $(basename $(patsubst $(FILE_LANG)/%,%,$(FILE_PATH)))
endif

.DEFAULT_GOAL := all
.PHONY: all build fr en draft watch lint verify check links test hooks stats preview social install clean help

# Shell functions shared by the recipes. Every recipe below is one shell script
# that starts with $(SH); no comment may appear inside this block.
#   need TOOL HINT            stop with a clear message when TOOL is missing
#   compile LANG DIR ONLY     run latexmk from src/ for one edition; auxiliary files and
#                             the PDF go to DIR; ONLY is the partial-build filter (or "");
#                             the output of latexmk is kept in a file and shown only on
#                             error (V=1: always)
#   pages PDF                 number of pages
#   langs                     the --lang options of the scripts, from L
define SH
set -eu; \
need() { \
  command -v "$$1" >/dev/null 2>&1 || { echo "error: '$$1' not found: $$2" >&2; exit 1; }; \
}; \
compile() { \
  need "$(LATEXMK)" "install TeX Live or MacTeX"; \
  mkdir -p "$$2"; \
  log="$$2/$(EDITION)-$$1.log"; out="$$2/$(EDITION)-$$1.latexmk.txt"; \
  if [ -n "$(V)" ]; then out=/dev/stdout; fi; \
  if ! ( cd src && REPORT_ONLY="$$3" \
         $(LATEXMK) -outdir="$$2" -auxdir="$$2" "$(EDITION)-$$1.tex" ) >"$$out" 2>&1; then \
    if [ -f "$$log" ] && grep -q -E '^[^ ]+\.(tex|sty|cls):[0-9]+: |^! ' "$$log"; then \
      grep -E -A3 '^[^ ]+\.(tex|sty|cls):[0-9]+: |^! ' "$$log" | head -n 24 >&2; \
    elif [ -f "$$out" ]; then \
      tail -n 15 "$$out" >&2; \
    fi; \
    echo "error: $(EDITION)-$$1.tex did not compile (full log: $$log)" >&2; \
    exit 1; \
  fi; \
}; \
pages() { pdfinfo "$$1" | awk '/^Pages:/ {print $$2}'; }; \
langs() { for l in $(L); do printf -- '--lang %s ' "$$l"; done; }; \
poppler="install Poppler (brew install poppler)"; \
uv="install uv (brew install uv, or see https://docs.astral.sh/uv/)"
endef

all: build

# Build the editions and copy the PDFs to DIST_DIR.
build:
	@$(SH); need pdfinfo "$$poppler"; mkdir -p "$(DIST_DIR)"; \
	for l in $(L); do \
	  pdf="$(DIST_DIR)/$(EDITION)-$$l.pdf"; \
	  echo "==> $(EDITION)-$$l"; \
	  compile "$$l" "$(BUILD_DIR)/$$l" ""; \
	  cp "$(BUILD_DIR)/$$l/$(EDITION)-$$l.pdf" "$$pdf"; \
	  echo "    ok: $$pdf, $$(pages "$$pdf") pages"; \
	done

fr en:
	@$(MAKE) --no-print-directory build L=$@

# Partial build of the first edition of L: only the content files whose path starts with
# one of the prefixes of ONLY. Nothing in the repository is modified.
draft:
	@$(SH); \
	if [ -z "$(ONLY)" ]; then \
	  echo "usage: make draft ONLY=year-2/s1 [L=en]   (path prefixes under src/<lang>/, comma-separated)" >&2; \
	  exit 1; \
	fi; \
	set -- $(L); l="$$1"; dir="$(BUILD_DIR)/draft-$$l"; log="$$dir/$(EDITION)-$$l.log"; \
	echo "==> $(EDITION)-$$l, only: $(ONLY)"; \
	compile "$$l" "$$dir" "$(ONLY)"; \
	grep -E 'undefined|Overfull \\hbox|Missing character' "$$log" | sort | uniq -c | head -n 30 || true; \
	echo "    pdf: $$dir/$(EDITION)-$$l.pdf"

# Rebuild the first edition of L on every save, as a test build (stop with Ctrl-C).
watch:
	@$(SH); need "$(LATEXMK)" "install TeX Live or MacTeX"; \
	set -- $(L); l="$$1"; dir="$(BUILD_DIR)/watch-$$l"; mkdir -p "$$dir"; \
	echo "==> watching $(EDITION)-$$l, pdf: $$dir/$(EDITION)-$$l.pdf"; \
	cd src && REPORT_ONLY="$(ONLY)" exec $(LATEXMK) -pvc -outdir="$$dir" -auxdir="$$dir" "$(EDITION)-$$l.tex"

# The sources of the report, without LaTeX: same structure in both editions, every label,
# citation and glossary key resolved, nothing unused, no manual layout, nothing confidential.
lint:
	@$(SH); need "$(UV)" "$$uv"; bad=0; \
	for check in structure references style; do \
	  $(UV) run --quiet scripts/check_$$check.py $$(langs) || bad=1; \
	done; \
	exit $$bad

# The log and the PDF of the last `make build`: no undefined reference, no overfull line,
# metadata, embedded fonts, extractable text.
verify:
	@$(SH); need pdfinfo "$$poppler"; need "$(UV)" "$$uv"; bad=0; \
	for l in $(L); do \
	  dir="$(BUILD_DIR)/$$l"; \
	  echo "==> $(EDITION)-$$l"; \
	  if [ ! -f "$$dir/$(EDITION)-$$l.pdf" ]; then \
	    echo "    FAIL: no build of this edition in $$dir, run 'make build L=$$l'" >&2; bad=1; continue; \
	  fi; \
	  set --; for text in $(EXPECT); do set -- "$$@" --expect "$$text"; done; \
	  $(UV) run --quiet scripts/check_build.py \
	    --log "$$dir/$(EDITION)-$$l.log" --pdf "$$dir/$(EDITION)-$$l.pdf" \
	    --min-pages $(MIN_PAGES) --max-overfull $(MAX_OVERFULL) "$$@" || bad=1; \
	done; \
	exit $$bad

# Everything CI checks, on a fresh build.
check: lint test build verify
	@echo "All checks passed"

# Every URL of the bibliography and of the text still answers (needs the network).
links:
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) run --quiet scripts/check_links.py

# The Python scripts themselves: lint, formatting, types and unit tests (settings in
# pyproject.toml). Nothing is modified: a problem is reported, as in CI.
test:
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) run --quiet ruff check scripts tests; \
	$(UV) run --quiet ruff format --check scripts tests; \
	$(UV) run --quiet ty check; \
	$(UV) run --quiet pytest -q

# Git hooks of .pre-commit-config.yaml, run by git before each commit: installed once per
# clone, then run on every file of the repository, as CI runs them.
hooks:
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) run --quiet pre-commit install; \
	$(UV) run --quiet pre-commit run --all-files

# Size of the report, from the sources: missions, figures, listings, words.
stats:
	@$(SH); need "$(UV)" "$$uv"; \
	for l in $(L); do \
	  echo "==> $(EDITION)-$$l"; \
	  $(UV) run --quiet scripts/report_stats.py --lang "$$l"; \
	done

# README previews: pages PREVIEW_PAGES of the French PDF of DIST_DIR, as PNG files.
preview:
	@$(SH); need pdftoppm "$$poppler"; \
	pdf="$(DIST_DIR)/$(EDITION)-fr.pdf"; \
	if [ ! -f "$$pdf" ]; then echo "error: $$pdf is missing, run 'make fr'" >&2; exit 1; fi; \
	mkdir -p "$(PREVIEW_DIR)"; n=0; \
	for page in $(PREVIEW_PAGES); do \
	  n=$$((n + 1)); \
	  pdftoppm -png -r $(PREVIEW_DPI) -f "$$page" -l "$$page" -singlefile "$$pdf" "$(PREVIEW_DIR)/preview-$$n"; \
	  echo "    $(PREVIEW_DIR)/preview-$$n.png (page $$page)"; \
	done

# Social preview of the repository: one PNG per theme (THEME).
social:
	@BUILD_DIR="$(BUILD_DIR)/social-preview" LATEXMK="$(LATEXMK)" \
	  sh social-preview/build.sh "$(THEME)"

# Python environment of the scripts and git hooks: once after cloning.
install:
	@$(SH); need "$(UV)" "$$uv"; \
	$(UV) sync; \
	$(UV) run --quiet pre-commit install

clean:
	@if [ "$(BUILD_DIR)" = / ]; then echo "error: refusing to delete /" >&2; exit 1; fi
	rm -rf "$(BUILD_DIR)"

help:
	@echo "make            build both editions into $(DIST_DIR)/ (same as: make build)"
	@echo "make fr         build the French edition only (make en: the English one)"
	@echo "make draft      build one chapter in a few seconds: make draft ONLY=year-2/s1"
	@echo "make watch      rebuild on every save (first edition of L; ONLY=... for one chapter)"
	@echo "make lint       check the sources: structure, references, style, confidentiality"
	@echo "make verify     check the log and the PDF of the last build"
	@echo "make check      lint, test, a fresh build and verify: what CI runs"
	@echo "make links      check that every URL of the report still answers"
	@echo "make test       lint, type-check and test the Python scripts of scripts/"
	@echo "make hooks      install the pre-commit hooks, then run them on every file"
	@echo "make stats      size of the report: missions, figures, listings, words"
	@echo "make preview    regenerate the README previews in $(PREVIEW_DIR)/"
	@echo "make social     build the social preview of the repository in social-preview/"
	@echo "make install    create the Python environment and install the git hooks"
	@echo "make clean      delete the build files in $(BUILD_DIR)"
	@echo
	@echo "Options:  L=fr                one edition instead of both (draft, watch: the first one)"
	@echo "          ONLY=year-2/s1      content kept by draft and watch (prefixes, comma-separated)"
	@echo "          FILE=src/fr/a/b.tex the chapter of one file, for draft and watch (sets L and ONLY)"
	@echo "          BUILD_DIR=/path     where auxiliary files and test builds go"
	@echo "          MIN_PAGES=100       smallest page count accepted by verify"
	@echo "          MAX_OVERFULL=2      widest overfull line accepted by verify, in points"
	@echo "          PREVIEW_PAGES='1 5' pages rendered by preview (PREVIEW_DPI=90)"
	@echo "          THEME=light         one theme of the social preview instead of both"
	@echo "          V=1                 show the output of latexmk"
