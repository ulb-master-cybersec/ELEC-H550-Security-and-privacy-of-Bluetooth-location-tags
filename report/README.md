# Research report

Entry point: `main.tex`. Language: English. Layout: A4, 11 pt article.

## Build

From this directory:

```sh
make pdf
make watch
make clean
```

Or use `latexmk main.tex` directly. `.latexmkrc` selects pdfLaTeX, disables shell
escape and places generated files in `build/`. Latexmk runs BibTeX and repeats
LaTeX passes when needed.

The empty starting bibliography can produce a `no citation commands` message
from BibTeX and an empty-bibliography warning. Latexmk treats the no-citation
case as a warning. Once a real entry is cited, the normal bibliography pipeline
works without a configuration change.

## Section map

| File | Section |
| --- | --- |
| `sections/00-abstract.tex` | Abstract |
| `sections/01-introduction.tex` | Introduction |
| `sections/02-background.tex` | Background |
| `sections/03-related-work.tex` | Related Work |
| `sections/04-research-questions.tex` | Research Questions |
| `sections/05-threat-model.tex` | Threat Model |
| `sections/06-methodology.tex` | Methodology |
| `sections/07-results.tex` | Results |
| `sections/08-discussion.tex` | Discussion |
| `sections/09-conclusion.tex` | Conclusion |
| `sections/10-contributions.tex` | Author Contributions |

Section headings are defined in `main.tex`; section files contain body text
only. Their initial comments are writing guidance and do not appear in the PDF.

## Bibliography and figures

Keep verified source records in `references.bib`. The `natbib` package supports
`\citep{key}` and `\citet{key}`. Only cited references are printed; no sources
are preselected by this skeleton.

Store final assets in `figures/`. `\includegraphics{filename}` searches that
directory. Source data and analysis code belong in `../experiments/`.
