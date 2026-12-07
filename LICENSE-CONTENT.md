# Licence of the report

The repository has two licences, because it contains two different things.

| What | Where | Licence |
| --- | --- | --- |
| The tooling: document class, LaTeX packages, build files, scripts, tests, workflows, social preview | `src/common/apprenticeship-report.cls`, `src/common/packages/`, `src/.latexmkrc`, `src/main.tex`, `Makefile`, `scripts/`, `tests/`, `.github/`, `social-preview/` | [MIT](./LICENSE) |
| The report: its text, diagrams, charts and screenshots, and the PDFs built from them | `src/fr/`, `src/en/`, `src/common/figures/`, `src/common/img/` (except `logos/`), `src/common/bibliography/`, the PDFs of the releases | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) |

## The report: CC BY-NC-ND 4.0

Copyright (c) 2023-2026 Dmytro Palahin.

The report is licensed under the Creative Commons Attribution-NonCommercial-NoDerivatives 4.0
International licence. You may copy and share it in any medium or format, provided that you:

- **give credit** to the author and link to the licence;
- do **not** use it for **commercial** purposes;
- do **not** distribute **modified** versions of it.

The full text of the licence: <https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode>.

You are welcome to reuse the tooling (MIT) to write a report of your own: replace the content
of `src/fr/` and `src/en/` with yours.

## Not covered by either licence

- The logos in `src/common/img/logos/` (Sup Galilée, Université Sorbonne Paris Nord, Société
  Générale Assurances) and the names of the companies and products mentioned in the report are
  the property of their owners. They appear only to identify the school and the company where
  the work was done. Their presence implies no endorsement.
- The report describes work done for Sogécap (Société Générale Assurances). It contains no
  source code, data or internal document of the company: code samples are simplified,
  anonymised examples, and figures are those already published in an anonymised form in the
  original semester reports.
