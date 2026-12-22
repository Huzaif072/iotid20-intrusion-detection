"""Colour results figure for the manuscript, drawn from results/leakage/summary.csv.

Usage (repository root):  python paper/make_figures.py
Writes paper/images/results_by_experiment.pdf
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "results" / "leakage" / "summary.csv").set_index("experiment")
order = ["A", "A_noid", "B", "C", "C2", "D1", "D2"]
labels = ["A", "A\nnoid", "B", "C", "C2", "D1", "D2"]
colors = {"A": "#1f77b4", "A_noid": "#1f77b4", "B": "#2ca02c", "C": "#2ca02c", "C2": "#2ca02c", "D1": "#ff7f0e", "D2": "#d62728"}

fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=False)
for ax, (metric, title) in zip(axes, [("macro_f1", "Macro F1"), ("normal_recall", "Normal-class recall")]):
    vals = [s.loc[e, metric + "_mean"] for e in order]
    errs = [s.loc[e, metric + "_std"] for e in order]
    ax.bar(range(len(order)), vals, yerr=errs, color=[colors[e] for e in order], capsize=2.5, edgecolor="black", linewidth=0.4)
    ax.set_xticks(range(len(order)), labels, fontsize=7)
    ax.set_ylim(0.5, 1.0)
    ax.set_title(title, fontsize=9)
    ax.tick_params(axis="y", labelsize=7)
    ax.grid(axis="y", alpha=0.3)
handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in ("#1f77b4", "#2ca02c", "#ff7f0e", "#d62728")]
fig.legend(handles, ["Random split, all rows", "Random split, deduplicated", "Group split by Flow_ID", "Group split by Src_IP"],
           loc="lower center", ncol=4, fontsize=6.5, frameon=False)
fig.tight_layout(rect=(0, 0.09, 1, 1))
out = ROOT / "paper" / "images" / "results_by_experiment.pdf"
fig.savefig(out)
print("wrote", out)
