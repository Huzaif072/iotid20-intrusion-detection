# Project report

`Project_Report.pdf` is the project report for the DevOps capstone (source: `Project_Report.tex`). The results tables are generated from `results/leakage/` through `paper/generated/tables.tex`; the figures are the screenshots in `docs/screenshots/`.

Rebuild (needs Docker; the TeX image is about 8 GB on first pull):
```bash
docker run --rm -v "$PWD":/w -w /w/report ghcr.io/xu-cheng/texlive-alpine:latest \
  sh -c 'latexmk -pdf -interaction=nonstopmode Project_Report.tex && latexmk -g -pdf -interaction=nonstopmode Project_Report.tex'
```
(Run from the repository root.)
