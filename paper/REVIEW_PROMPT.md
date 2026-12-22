# Prompt for the second model ("LLM B", the reviewer)

The guide's workflow needs a **different** model to review the draft: it must not be the model that wrote it (Claude). Use any other assistant. Attach these files to the same conversation, then paste the prompt below.

**Attach**
- `paper/main.tex`
- `paper/refs.bib`
- `results/leakage/summary.csv`, `results/leakage/per_run.csv`, `results/leakage/audit.json`, `results/leakage/time_diagnostic.txt`
- `paper/generated/tables.tex`
- `notes/Research_Paper_Mistakes_Guide.pdf`
- `paper/VERIFICATION.md`

**Prompt**

> You are a strict peer reviewer for a journal article (target journal: IET Networks). Review `main.tex` against the attached results files and the attached writing guide. Work only from the attached files. Do not use outside knowledge to invent facts, and do not add references.
>
> 1. **Score the paper out of 10**, and justify the score in five sentences.
> 2. **Find inconsistent values.** Check every number in the text, the abstract and the tables against `summary.csv`, `per_run.csv`, `audit.json` and `time_diagnostic.txt`. List each mismatch as: location, value in the paper, value in the file, file and row.
> 3. **Check each rule of the attached guide** (format and length, required content, research questions, figures, citations, results, writing style). For each rule, say PASS or FAIL with the line or passage that decides it.
> 4. **Claims without support.** List sentences that state a fact about a cited paper, the dataset or the system that the attached files do not support.
> 5. **Logic and wording.** List contradictions, overstated conclusions (for example attributing the group-split drop to leakage alone), tense changes, "we", the word "Section", and unexplained abbreviations.
> 6. Give a numbered list of the **ten most important fixes**, most important first.
>
> Return the review as plain text. Do not rewrite the paper.

**After the review**
1. Give the review back to the writing model (Claude) and ask for version 2, then repeat with the reviewer until the score and the issue list stop improving (the guide asks for version 3 or 4).
2. Check every number the reviewer flags yourself against the results files. Reviewers make mistakes too.
3. Only then do the author's own rewrite and the reference checks (`REFERENCE_LINKS.md`, `VERIFICATION.md`).
4. Keep the reviewer's output and the model names, so the AI-use disclosure can state what was used.
