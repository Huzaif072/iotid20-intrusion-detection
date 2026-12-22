"""Explain why the chronological split (Experiment D3) cannot be evaluated.

Prints, for each class, how many records there are and when they occur, the class counts per
calendar day, and the class counts on each side of the 80/20 chronological cut.
Run from the project root:  python scripts/time_diagnostic.py
Output is also saved to results/leakage/time_diagnostic.txt (statistics only, no raw data).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from leakage_experiments import ROOT, find_id_cols, load_dataset, norm  # noqa: E402
from train_model import clean  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--out", default=str(ROOT / "results" / "leakage" / "time_diagnostic.txt"))
    a = ap.parse_args()

    _, df = load_dataset(Path(a.data_dir))
    X, y = clean(df)
    del df
    col = next((c for c in find_id_cols(X.columns, []) if norm(c) == "timestamp"), None)
    if col is None:
        raise SystemExit("No Timestamp column found")
    t = pd.to_datetime(X[col], errors="coerce", dayfirst=True)
    lines = [f"Timestamp column: {col}", f"Parsed: {t.notna().mean():.4%} of {len(t):,} rows", ""]

    d = pd.DataFrame({"t": t.values, "y": y.values}).dropna()
    lines.append("Per class: rows, first time, last time")
    for cls, g in d.groupby("y"):
        lines.append(f"  {cls}: {len(g):,} rows, {g['t'].min()} to {g['t'].max()}")

    lines += ["", "Rows per calendar day and class:"]
    per_day = d.assign(day=d["t"].dt.date).groupby(["day", "y"]).size().unstack(fill_value=0)
    lines.append(per_day.to_string())

    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    cut = int(0.8 * len(d))
    lines += ["", f"Chronological 80/20 cut at {d['t'].iloc[cut]}"]
    for name, part in (("train (earlier 80%)", d.iloc[:cut]), ("test (later 20%)", d.iloc[cut:])):
        counts = part["y"].value_counts().to_dict()
        lines.append(f"  {name}: {len(part):,} rows, class counts {counts}, "
                     f"{part['t'].min()} to {part['t'].max()}")
    text = "\n".join(lines)
    print(text)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n")


if __name__ == "__main__":
    main()
