# Project status

From this directory, generate the PDF with:

```sh
make pdf
```

Output: `build/project_status.pdf`. Alternatively, run `make status` from the
repository root. `latexmk project_status.tex` also works from this directory.
Latexmk repeats LaTeX passes to resolve citations and cross-references.

Requirements: GNU Make, pdfLaTeX, `latexmk`, and the LaTeX packages used by
`project_status.tex`. On Ubuntu or Debian:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  make latexmk texlive-latex-recommended lmodern
```

Edit `project_status.tex`, then rebuild. For automatic rebuilding or cleanup:

```sh
make watch
make clean
```
