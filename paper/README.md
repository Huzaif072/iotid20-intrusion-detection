# Manuscript (draft v1)

Target journal: **IET Networks** (Wiley template, class `USG`, option `ASNA`).
Compiled PDF: [`Journal_Manuscript.pdf`](Journal_Manuscript.pdf). Source: `main.tex`, `refs.bib`, `generated/`, `images/`.

> **Status: draft v1.** It follows the structure and rules of `Research_Paper_Mistakes_Guide.pdf`, but it is **not** a finished paper. It still needs the second-model review, the author's rewrite in their own words, verification of every reference against its source, and the evidence marked `TODO`. See [`VERIFICATION.md`](VERIFICATION.md).

## Citing the code
The version described by the paper is the GitHub release `v1.0.0`. No DOI is assigned. A DOI can be added later by archiving the release with Zenodo, which is optional.

## Build
```bash
# needs Docker; no local TeX installation required
docker run --rm -v "$PWD":/w -w /w ghcr.io/xu-cheng/texlive-alpine:latest \
  sh -c 'latexmk -pdf -interaction=nonstopmode main.tex && latexmk -g -pdf -interaction=nonstopmode main.tex'
cp main.pdf Journal_Manuscript.pdf
```
(Run the commands from this folder. The second `latexmk` pass refreshes the page total in the footer.)

## Regenerate the numbers
All results tables and the results figure are generated from `results/leakage/` (read-only):
```bash
pip install -r paper/requirements-paper.txt
python paper/make_tables.py     # writes paper/generated/tables.tex
python paper/make_figures.py    # writes paper/images/results_by_experiment.pdf
```

## Check the guide's rules mechanically
```bash
python paper/check_guide.py     # page count, word counts, citation rules, "we"/"Section", figures, glossary
```
It tests only what a script can test; the human items are listed in `VERIFICATION.md`.

## Changes to the template files
- `wileyNJD-Chicago.bst` was **replaced** by natbib's `unsrtnat.bst` (same file name, because the class requests it). The template style sorts references alphabetically; the guide requires numbers in order of first appearance. The original file is not needed.
- `\appendix` is not used (it restarts figure and table numbers); the appendix is an unnumbered section, and `\clearpage` precedes `\end{document}` so the footer's page total counts the final floats.
- `\todo{...}` prints a red marker. Search `main.tex` for `\todo` before submission.
