# What was verified, what was not (manuscript draft v1)

## Drafting workflow status (guide section 1)
| Step | Status |
|---|---|
| LLM A writes version 1 | Done (Claude, Anthropic) |
| LLM B scores the draft out of 10 and finds inconsistent values | **Not done.** Run a different model on `main.tex` and the results files |
| LLM A corrects, versions 2 to 4 | **Not done** |
| Author checks every claim, value and reference | **Not done** (this file is the checklist) |
| Author rewrites in their own words; AI use disclosed | **Not done.** The disclosure paragraph in `main.tex` is a placeholder |
| No "AI humanizer" used | Nothing of the kind was used |

## References: 30 entries, each looked up
Each entry below was searched by title, authors and venue, and a matching record (same authors, year and venue) was found in the search results on 2026-12-23. That shows the paper **exists**. It does **not** show that the paper supports the sentence that cites it. Open each source and tick the last column.

| # | Key | What the search confirmed | Used in the manuscript for | Author checked |
|---:|---|---|---|---|
| 1 | Ullah2020 | LNCS 12109, pp. 508-520, DOI 10.1007/978-3-030-47358-7_52. The authors' dataset page also asks users to cite their 2020 IEEE SMC botnet-dataset paper for dataset details; consider adding it | IoTID20 introduced | [ ] |
| 2 | Zaki2026 | The base paper; its PDF is in `notes/` and was read for the claims about it | Base model, 80/20, k=70, 1.0000, Table 18 | [ ] |
| 3 | Sommer2010 | IEEE S&P 2010, pp. 305-316, DOI 10.1109/SP.2010.25 | Intrusion detection differs from closed-world ML problems | [ ] |
| 4 | Arp2022 | USENIX Security 2022, pp. 3971-3988; 30 papers reviewed. The names of the pitfalls (sampling bias, data snooping, unrealistic settings) are from my knowledge of the paper, not from the search | Recurring pitfalls | [ ] |
| 5 | Kapoor2023 | Patterns 4(9):100804; 294 papers, 17 fields (published version; the preprint says 329) | Leakage prevalence | [ ] |
| 6 | Tavallaee2009 | CISDA 2009, DOI 10.1109/CISDA.2009.5356528. The 78% and 75% duplicate figures come from search summaries of the paper, not from the PDF | KDD Cup 99 redundancy | [ ] |
| 7 | Engelen2021 | IEEE S&P Workshops 2021, pp. 7-12; more than 20% of traces rebuilt or relabelled | CICIDS2017 flaws | [ ] |
| 8 | Breiman2001 | Machine Learning 45(1):5-32 | Random Forest; robust to noise versus boosting | [ ] |
| 9 | Sharafaldin2018 | ICISSP 2018, pp. 108-116 | CIC-IDS2017 description | [ ] |
| 10 | Moustafa2015 | MilCIS 2015, pp. 1-6 (DOI not shown in results, so none is listed) | UNSW-NB15 description | [ ] |
| 11 | Alsaedi2020 | IEEE Access 8:165130-165150 | TON_IoT description | [ ] |
| 12 | Koroniotis2019 | FGCS 100:779-796 (DOI not shown in results, so none is listed) | Bot-IoT description | [ ] |
| 13 | Hindy2020 | IEEE Access 8:104650-104675 | Dataset limitations | [ ] |
| 14 | Ferrag2020 | JISA 50:102419, DOI 10.1016/j.jisa.2019.102419 | Survey of 35 datasets | [ ] |
| 15 | Mirsky2018 | NDSS 2018, DOI 10.14722/ndss.2018.23204 | Kitsune; Raspberry Pi evaluation | [ ] |
| 16 | Meidan2018 | IEEE Pervasive Computing 17(3):12-22 | N-BaIoT | [ ] |
| 17 | Ullah2022 | IEEE Access 10:62722-62750 | Recurrent IoT detectors; lightweight binary model | [ ] |
| 18 | Lanvin2022 | CRiSIS 2022, LNCS 13857, pp. 18-33. Note the surname is Majorczyk | CICIDS2017 labelling errors | [ ] |
| 19 | Allamanis2019 | Onward! 2019 (pages and DOI not shown in results, so none is listed) | Duplication inflates metrics (code) | [ ] |
| 20 | Kaufman2012 | TKDD 6(4), DOI 10.1145/2382577.2382579 | Leakage formalisation | [ ] |
| 21 | Roberts2017 | Ecography 40(8):913-929 | Block cross-validation caution | [ ] |
| 22 | Pendlebury2019 | USENIX Security 2019, pp. 729-746 | Spatial and temporal bias | [ ] |
| 23 | Saito2015 | PLoS ONE 10(3):e0118432 | Precision-recall on imbalanced data | [ ] |
| 24 | Pedregosa2011 | JMLR 12:2825-2830 | scikit-learn | [ ] |
| 25 | Gundersen2018 | AAAI 2018, pp. 1644-1651 | 400 papers; none documented all variables | [ ] |
| 26 | Pineau2021 | JMLR 22(164):1-20 | NeurIPS reproducibility programme | [ ] |
| 27 | Sculley2015 | NIPS 2015, pp. 2503-2511 | Hidden technical debt | [ ] |
| 28 | Kreuzberger2023 | IEEE Access 11:31866-31879 | MLOps definition | [ ] |
| 29 | Merkel2014 | Linux Journal 2014, issue 239 | Containers | [ ] |
| 30 | Rahman2019 | IST 108:65-77 | Infrastructure-as-code mapping study | [ ] |

**Removed, could not be verified:** `Reddy2026` ("A Hybrid LightGBM and Attention-Based Deep Network for Multi-Class Network Intrusion Detection Across IoT Datasets", *Discover Internet of Things*, 2026), present in the earlier draft's `refs.bib`. The search returned no record of it. Confirm it exists before using it, or leave it out.
**Considered and not used:** the Lashkari et al. Tor-traffic paper as a CICFlowMeter reference, because nothing found links it to that tool.

## Comparison table (results of other studies)
The six rows for other studies are copied from Table 18 of the base paper (read from its PDF), and the original six studies were **not** looked up. The table says so. If you want to cite them directly, verify each original and add it to the reference list (which would then exceed 30 unless others are dropped).

## Where every number comes from
| Numbers | Source |
|---|---|
| Audit counts, identifier statistics, dataset checksum | `results/leakage/audit.json` |
| All experiment tables and the results figure | generated by `make_tables.py` and `make_figures.py` from `results/leakage/summary.csv` and `per_run.csv` |
| Normal and Anomaly time spans, chronological cut | `results/leakage/time_diagnostic.txt` |
| Chronological split on deduplicated data (27,530 Normal, 181,608 and 52,285 Anomaly) | recomputed from the raw file on 2026-12-23; not stored in `results/` |
| Image sizes, memory use, latency, test counts, CI timings | measured on the development machine and the GitHub runners of pull request #2 |
| EC2 deployment (instance, deploy time, memory, latency, Ansible runs, reachability) | output of `deploy/collect_metrics.sh` and the terminal runs on the instance, 22 December 2026 UTC; screenshots in `docs/screenshots/` |
| Base-paper facts | read from the PDF in `notes/` |

The generated tables replaced hand-typed numbers in the earlier draft, which had four small errors in standard deviations (for example 0.0004 where the data say 0.0005).

## Claims to double-check
- "A text search of the extracted text of the base paper found no description of duplicate-record handling or of the identifier columns." True of the extracted text (no occurrences of *duplicate*, *Flow_ID*, *Src_IP*, *Timestamp*, *identifier*), but read the paper's methodology yourself before keeping the sentence.
- The related-work descriptions of datasets and of Kitsune, N-BaIoT, Ullah and Mahmoud (2022) come from abstracts and search summaries, not from the full papers.
- The numbers "about 98%" in the Introduction: a 1/3 false-alarm rate on a 6.4% Normal class gives 1 - 0.064/3 = 97.9%.

## Evidence still missing (the paper is honest about each one)
One `\todo` marker remains in `main.tex`: the AI-use disclosure. The author email and release tag (v1.0.0, no DOI) are filled in. The EC2 deployment has been done and is recorded with measured values; those numbers come from one instance and 20 sequential requests.

## Rules from the guide that need a human
Authentic and relevant references (checked above, to be confirmed), text in the author's own words, past/present/future tense and consistent voice (checked only for "we" and "Section"), grammar, and the AI-use disclosure.
