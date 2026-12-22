"""IoTID20 dataset tooling: reproducible sample + leakage-safe cleaning.

Two sub-commands (run from the repository root):

  python dataset/preprocess.py sample [--raw CSV] [--out CSV] [--n 5000] [--seed 42]
      Draws the small, committed demonstration sample from the full 308 MB CSV.

  python dataset/preprocess.py clean --input CSV --output CSV
      Applies the SAME cleaning the model training uses (scripts/train_model.py:clean)
      and writes a features + Label table.

What `clean` does (and why):
  1. +/-inf -> NaN            Flow-rate features divide by zero durations; models cannot ingest inf.
  2. drop rows without Label  A row without a target cannot be used for supervised learning.
  3. drop Label/Cat/Sub_Cat   Target columns must never be predictors (target leakage).
  4. drop all-empty columns   Nothing to learn from.
  5. numeric-looking text     Columns that are >98 % numeric text are converted to numbers.

What it deliberately does NOT do: imputation, scaling, one-hot encoding and feature selection.
Those steps learn statistics (medians, means, categories, ANOVA scores) from data. They are fitted
inside the model pipeline on the training split only, so the test split never influences them.
Doing them here, on the whole file, would leak test information into training.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from train_model import clean  # noqa: E402  single source of truth for cleaning

DEFAULT_RAW = ROOT / "data" / "raw" / "IoT Network Intrusion Dataset.csv"
DEFAULT_SAMPLE = ROOT / "dataset" / "iotid20_sample.csv"
NORMAL = "Normal"
TARGET_COLUMNS = ("Label", "Cat", "Sub_Cat")


def make_sample(raw: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    """Balanced two-class sample: n/2 Normal rows and n/2 Anomaly rows.

    - Rows that duplicate another row in the 83 input features are removed first (the definition
      the leakage audit uses), so no two sample rows have identical predictors.
    - Anomaly rows are spread evenly over the attack sub-categories (all of them appear).
    - Deterministic for a given seed.
    """
    if n < 20 or n % 2:
        raise ValueError("n must be an even number >= 20")
    features = [c for c in raw.columns if c not in TARGET_COLUMNS]
    df = raw.drop_duplicates(subset=features).reset_index(drop=True)
    normal = df[df["Label"] == NORMAL]
    attacks = df[df["Label"] != NORMAL]
    half = n // 2

    parts = [normal.sample(n=min(half, len(normal)), random_state=seed)]
    subcats = sorted(attacks["Sub_Cat"].unique())
    base, extra = divmod(half, len(subcats))
    for i, sub in enumerate(subcats):
        group = attacks[attacks["Sub_Cat"] == sub]
        parts.append(group.sample(n=min(base + (1 if i < extra else 0), len(group)), random_state=seed))
    out = pd.concat(parts).sample(frac=1, random_state=seed).reset_index(drop=True)
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample", help="draw the committed demonstration sample")
    s.add_argument("--raw", type=Path, default=DEFAULT_RAW)
    s.add_argument("--out", type=Path, default=DEFAULT_SAMPLE)
    s.add_argument("--n", type=int, default=5000)
    s.add_argument("--seed", type=int, default=42)
    c = sub.add_parser("clean", help="apply the training-time cleaning to a CSV")
    c.add_argument("--input", type=Path, default=DEFAULT_SAMPLE)
    c.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(argv)

    if a.cmd == "sample":
        raw = pd.read_csv(a.raw, low_memory=False)
        out = make_sample(raw, a.n, a.seed)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(a.out, index=False)
        print(f"Wrote {len(out):,} rows to {a.out} ({a.out.stat().st_size:,} bytes)")
        print(out["Label"].value_counts().to_string())
        print(out["Sub_Cat"].value_counts().to_string())
    else:
        df = pd.read_csv(a.input, low_memory=False)
        X, y = clean(df)
        X.assign(Label=y.values).to_csv(a.output, index=False)
        print(f"Wrote {len(X):,} rows x {X.shape[1]} features + Label to {a.output}")


if __name__ == "__main__":
    main()
