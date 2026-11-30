# Minimal Makefile used while the chapters are being written; the full one replaces it.
#
#   make draft ONLY=year-2/s1 [L=fr] [BUILD_DIR=/tmp/apr-build/y2s1]
L         ?= fr
ONLY      ?=
BUILD_DIR ?= /tmp/apr-build/draft-$(L)

.PHONY: draft
draft:
	@mkdir -p "$(BUILD_DIR)"
	@cd src && REPORT_ONLY="$(ONLY)" latexmk -outdir="$(BUILD_DIR)" -auxdir="$(BUILD_DIR)" \
	  apprenticeship-report-$(L).tex >"$(BUILD_DIR)/latexmk.txt" 2>&1 \
	  || { grep -E -A3 '^[^ ]+\.(tex|sty|cls):[0-9]+: |^! ' "$(BUILD_DIR)/apprenticeship-report-$(L).log" | head -n 30; \
	       echo "error: build failed (log: $(BUILD_DIR)/apprenticeship-report-$(L).log)"; exit 1; }
	@grep -E 'undefined|Overfull \\hbox|Missing character' "$(BUILD_DIR)/apprenticeship-report-$(L).log" | sort | uniq -c | head -n 30 || true
	@echo "ok: $(BUILD_DIR)/apprenticeship-report-$(L).pdf"
