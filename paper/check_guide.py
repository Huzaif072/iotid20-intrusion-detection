"""Mechanical checks of the manuscript against Research_Paper_Mistakes_Guide.pdf.

Usage (repository root):  python paper/check_guide.py
Only items a script can test are checked; the rest of the guide's checklist needs a human
(authenticity of references, rewriting in the author's own words, LLM-B review, AI disclosure).
Exit status is non-zero if any check fails.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
tex = (HERE / "main.tex").read_text(encoding="utf-8")
bib = (HERE / "refs.bib").read_text(encoding="utf-8")
log = (HERE / "main.log").read_text(encoding="utf-8", errors="ignore") if (HERE / "main.log").exists() else ""
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def section(name, nxt):
    a = tex.index(r"\section{" + name + "}")
    b = tex.index(r"\section{" + nxt + "}")
    return tex[a:b]


def words(s):
    s = re.sub(r"\\cite\{[^}]*\}", "", s)
    s = re.sub(r"\\(section|subsection|label|ref)\{[^}]*\}", "", s)
    s = re.sub(r"\\(textbf|texttt|emph)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    s = re.sub(r"[{}$\\~]", " ", s)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-.,]*", s))


intro = section("Introduction", "Related Work")
rw = section("Related Work", "Research Questions")
rq = section("Research Questions", "Methodology")

m = re.search(r"\((\d+) pages", log)
pages = int(m.group(1)) if m else None
check("Maximum 12 pages", pages is not None and pages <= 12, f"{pages} pages" if pages else "compile first")
check("Introduction about 800 words", 700 <= words(intro) <= 900, f"{words(intro)} words")
check("Related Work 1500-2000 words", 1500 <= words(rw) <= 2000, f"{words(rw)} words")
n_intro = len(re.findall(r"\\cite\{", intro))
check("Only 7-8 citations in the Introduction", 7 <= n_intro <= 8, f"{n_intro}")

worst = 0
for part in re.split(r"\n\s*\n", tex):
    n = sum(len(c.split(",")) for c in re.findall(r"\\cite\{([^}]*)\}", part))
    worst = max(worst, n)
check("At most 2 citations in any paragraph", worst <= 2, f"max {worst}")

bib_keys = re.findall(r"^@\w+\{([^,]+),", bib, flags=re.M)
cited = [k.strip() for c in re.findall(r"\\cite\{([^}]*)\}", tex) for k in c.split(",")]
check("30 references in the bibliography", len(bib_keys) == 30, f"{len(bib_keys)}")
check("Every reference is cited and every citation exists", set(bib_keys) == set(cited),
      f"uncited={sorted(set(bib_keys) - set(cited))} missing={sorted(set(cited) - set(bib_keys))}")
check("No citation-range commands", not re.search(r"\\cite[a-z]*\{[^}]*\}\s*--", tex))

n_rq = len(re.findall(r"\\item", rq))
check("At most 3 research questions, as bullets", 1 <= n_rq <= 3 and "\\begin{itemize}" in rq, f"{n_rq}")
body = re.sub(r"\\[a-zA-Z]+", " ", tex)
check('No "we"', not re.search(r"\b[Ww]e\b", body))
check('No "Section" used for parts of the paper', not re.search(r"\bSections?\b", tex))
title = re.search(r"\\title\{([^}]*)\}", tex).group(1)
check('Title is a statement (no "How", no question)', not title.startswith("How") and "?" not in title, title[:50] + "...")
check("Exactly 2 system diagrams (TikZ figures)", tex.count(r"\begin{tikzpicture}") == 2)
fig_script = (HERE / "make_figures.py").read_text(encoding="utf-8")
check("Figures use colour", len(re.findall(r"box=\w+!\d+", tex)) >= 10 and bool(re.search(r"#[0-9a-fA-F]{6}", fig_script)))
check("Diagrams named by content", "Proposed Methodology" in tex and "Detailed Methodology" in tex and "High-Level" not in tex)
check("Precision and recall formulas present", r"\mathrm{Precision}" in tex and r"\mathrm{Recall}" in tex)
check("Formal pseudocode present", tex.count(r"\begin{algorithmic}") >= 2)
check("Glossary present", r"\section*{Glossary}" in tex)
check("Data leakage explained inside the Methodology", "Data leakage and its prevention" in section("Methodology", "System Architecture, DevOps Pipeline, and Reproducibility"))
check("Comparison table marks the base paper", "base paper is marked" in tex)
check("Required reproducibility section present", "System Architecture, DevOps Pipeline, and Reproducibility" in tex)

# abbreviations: all-caps tokens in the body that the glossary does not define
gloss = tex[tex.index(r"\section*{Glossary}"):tex.index(r"\bmsubsection*{Author Contributions}")]
defined = set(re.findall(r"\\textbf\{([^}]+)\}:", gloss))
text_only = re.sub(r"\\(cite|ref|label|input|includegraphics|url)\{[^}]*\}", "", tex)
text_only = re.sub(r"\\texttt\{[^}]*\}", "", text_only)
tokens = set(re.findall(r"\b[A-Z][A-Z0-9]{1,}\b", re.sub(r"\\[a-zA-Z]+", " ", text_only)))
ignore = {"TODO", "IET", "NB15", "ID", "SHA", "TON", "CIC", "IDS2017", "KDD", "CUP", "RQ1", "RQ2", "RQ3", "D1", "D2", "D3", "C2", "A", "ORIGINAL", "ARTICLE", "DUPLICATES", "IDENTIFIERS", "IN", "IOTID20", "INTRUSION", "DETECTION", "AMIR", "SAINT", "MRDT", "HTTP", "DOI", "ABSTRACT", "AND", "ASNA", "USG", "CICIDS2017"}
undefined = sorted(t for t in tokens if t not in defined and t not in ignore and not re.fullmatch(r"[A-Z]\d?", t))
print(f"[INFO] all-caps tokens not in the glossary (review by hand): {undefined}")

todos = len(re.findall(r"\\todo\{", tex))
print(f"[INFO] {todos} TODO markers remain for the author (search main.tex for \\todo)")
sys.exit(0 if all(results) else 1)
