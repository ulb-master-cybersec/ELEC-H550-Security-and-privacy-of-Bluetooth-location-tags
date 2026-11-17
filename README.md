# Security and Privacy of Bluetooth Location Tags

ELEC-H550 research project.

| Directory | Purpose |
| --- | --- |
| `report/` | English LaTeX report, bibliography and final figures |
| `status/` | LaTeX project status document |
| `experiments/` | Future experimental code, configuration and data |

## Build the report

Requirements: GNU Make, a TeX distribution with pdfLaTeX and BibTeX, and `latexmk`.

On Ubuntu or Debian:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  make latexmk texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended lmodern
```

From the repository root:

```sh
make report
```

Output: `report/build/main.pdf`.

To build the project status document, run `make status` from the repository root
or `make pdf` from `status/`. Output: `status/build/project_status.pdf`.
See [status/README.md](status/README.md) for details.

```sh
make watch   # rebuild when report sources change
make clean   # remove generated report files
```

Alternatively, run `latexmk main.tex` from `report/`. On Windows, the latter
works with MiKTeX and latexmk's Perl dependency installed. MacTeX includes the
TeX tools; GNU Make is needed only for the `make` commands.

## Write the report

- Edit the section files in `report/sections/`.
- Set the title, author names and date in `report/metadata.tex`.
- Add verified BibTeX records to `report/references.bib`, then use `\citep{key}`
  or `\citet{key}` in the text.
- Put report figures in `report/figures/`.

See [report/README.md](report/README.md) for the section map and build details.
The skeleton deliberately contains no research findings, experimental protocol,
measurements or example references. Empty-bibliography warnings are expected
until the first source is cited.

## Keep experiments separate

The report build does not run experimental code or read files from
`experiments/`. Keep experiment-specific dependencies inside that directory.
Copy selected, validated figures into `report/figures/` when they are ready to
use in the report.

## GitHub Actions

`.github/workflows/report.yml` builds the PDF when report files, build files or
the workflow change, and can also be run manually. Download the `report-pdf`
artifact from a successful run. Experiment-only changes do not trigger this job.
