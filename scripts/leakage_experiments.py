"""Leakage-aware evaluation of the IoTID20 Random Forest baseline.

Implements the planned work in IoTID20_Selected_Research_Gap.txt:

  A      original baseline: all rows, identifier features kept, stratified random 80/20 split
  A_noid factorial cell: all rows, identifier features removed, random split
  B      exact duplicates removed BEFORE the split, identifiers kept, random split
  C      B with identifier features removed, random split
  C2     duplicates removed again in the reduced (no identifier) feature space, random split
  D1     C2 data, stratified group split by Flow_ID (no group overlap)
  D2     C2 data, stratified group split by Src_IP (no group overlap)
  D3     C2 data, chronological split by Timestamp (train earlier than test)

The model is the same pipeline as scripts/train_model.py (median imputation, scaling, one-hot
encoding, ANOVA SelectKBest up to 70, Random Forest 50 trees, depth 15, leaf 4, sqrt features).
All preprocessing and feature selection are fitted on the training part only.

Nothing here is a result until you run it on the real dataset. Run from the project root:

  python scripts/leakage_experiments.py --audit-only
  python scripts/leakage_experiments.py --seeds 42 43 44 45 46 --n-jobs 2

Outputs go to results/leakage/ (metrics only, no raw data).
"""
import argparse
import hashlib
import io
import json
import platform
import re
import sys
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_model import clean  # identical cleaning to the deployed baseline

warnings.filterwarnings("ignore")

RECORDED_BASELINE = {"accuracy": 0.9986656759110557, "macro_f1": 0.9943800273499405}

ID_NAMES = {"flowid", "srcip", "sourceip", "dstip", "destip", "destinationip", "timestamp"}

DESCRIPTIONS = {
    "A": "All rows, identifiers kept, random split",
    "A_noid": "All rows, identifiers removed, random split",
    "B": "Deduplicated, identifiers kept, random split",
    "C": "Deduplicated, identifiers removed, random split",
    "C2": "Deduplicated in reduced space, identifiers removed, random split",
    "D1": "C2 data, group split by Flow_ID",
    "D2": "C2 data, group split by Src_IP",
    "D3": "C2 data, chronological split by Timestamp",
}
ALL_EXPERIMENTS = list(DESCRIPTIONS)


def norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


# -------------------------------------------------------------------- loading

def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_dataset(folder):
    paths = sorted(folder.rglob("*.csv"))
    if not paths:
        raise FileNotFoundError(f"No CSV in {folder}; run scripts/download_dataset.py first")
    best = None
    for p in paths:
        df = pd.read_csv(p, low_memory=False)
        df.columns = [str(c).strip() for c in df.columns]
        if any(c.casefold() == "label" for c in df.columns):
            if best is None or len(df) > len(best[1]):
                best = (p, df)
    if best is None:
        raise ValueError("No CSV with a Label column found")
    return best


def find_id_cols(columns, extra):
    wanted = ID_NAMES | {norm(c) for c in extra}
    return [c for c in columns if norm(c) in wanted]


# ---------------------------------------------------------------------- audit

def label_purity(codes, y):
    """Fraction of rows whose identifier value occurs with exactly one label."""
    tmp = pd.DataFrame({"g": codes, "y": y})
    n_labels = tmp.groupby("g")["y"].transform("nunique")
    return float((n_labels == 1).mean())


def run_audit(X, y, id_cols, meta):
    n = len(X)
    out = dict(meta)
    out["rows"] = n
    out["feature_columns"] = int(X.shape[1])
    out["class_counts"] = {str(k): int(v) for k, v in y.value_counts().items()}
    out["missing_cells"] = int(X.isna().sum().sum())
    out["identifier_columns_found"] = id_cols
    out["identifier_columns_expected_but_missing"] = sorted(
        {"Flow_ID", "Src_IP", "Dst_IP", "Timestamp"} - {c for c in id_cols})

    Xy = X.assign(__label__=y.values)
    full_dup = Xy.duplicated()
    pred_dup = X.duplicated()
    out["exact_duplicate_full_records"] = int(full_dup.sum())
    out["exact_duplicate_predictor_rows"] = int(pred_dup.sum())
    out["duplicate_full_records_by_class"] = {str(k): int(v) for k, v in y[full_dup.values].value_counts().items()}
    hashes = pd.util.hash_pandas_object(X, index=False).values
    tmp = pd.DataFrame({"h": hashes, "y": y.values})
    nun = tmp.groupby("h")["y"].nunique()
    conflict_hashes = nun[nun > 1].index
    out["identical_predictors_with_conflicting_labels_groups"] = int(len(conflict_hashes))
    out["rows_in_conflicting_label_groups"] = int(tmp["h"].isin(conflict_hashes).sum())

    reduced = X.drop(columns=id_cols)
    out["features_after_identifier_removal"] = int(reduced.shape[1])
    out["exact_duplicate_full_records_after_identifier_removal"] = int(
        reduced.assign(__label__=y.values).duplicated().sum())

    ids = {}
    for c in id_cols:
        s = X[c]
        codes = pd.factorize(s.fillna("__missing__").astype(str))[0]
        vc = pd.Series(codes).value_counts()
        entry = {
            "unique_values": int(len(vc)),
            "null_count": int(s.isna().sum()),
            "rows_sharing_value_with_another_row": int(pd.Series(codes).duplicated(keep=False).sum()),
            "largest_value_share_of_rows": float(vc.iloc[0] / n),
            "label_pure_row_fraction": label_purity(codes, y.values),
        }
        if norm(c) == "timestamp":
            parsed = pd.to_datetime(s, errors="coerce", dayfirst=True)
            entry["timestamp_parse_rate"] = float(parsed.notna().mean())
            if parsed.notna().any():
                entry["timestamp_min"] = str(parsed.min())
                entry["timestamp_max"] = str(parsed.max())
        ids[c] = entry
    out["identifier_stats"] = ids
    return out


# ------------------------------------------------------------ model and metrics

def fit_eval(Xtr, ytr, Xte, yte, seed, n_jobs, measure_size):
    numeric = Xtr.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in Xtr.columns if c not in numeric]
    num = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    cat = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")),
                    ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=True))])
    pre = ColumnTransformer([("numeric", num, numeric), ("categorical", cat, categorical)],
                            sparse_threshold=1.0)
    t0 = time.perf_counter()
    Ztr = pre.fit_transform(Xtr)
    encoded = Ztr.shape[1]
    k = min(70, encoded)
    sel = SelectKBest(f_classif, k=k).fit(Ztr, ytr)
    model = RandomForestClassifier(n_estimators=50, max_depth=15, min_samples_leaf=4,
                                   max_features="sqrt", n_jobs=n_jobs, random_state=seed)
    model.fit(sel.transform(Ztr), ytr)
    train_seconds = time.perf_counter() - t0
    t1 = time.perf_counter()
    pred = model.predict(sel.transform(pre.transform(Xte)))
    infer_seconds = time.perf_counter() - t1
    size_mb = None
    if measure_size:
        buf = io.BytesIO()
        joblib.dump((pre, sel, model), buf, compress=3)
        size_mb = buf.getbuffer().nbytes / 1e6
    return pred, {"encoded_features": int(encoded), "selected_features": int(k),
                  "train_seconds": train_seconds,
                  "inference_ms_per_1000_rows": infer_seconds / max(len(yte), 1) * 1e6,
                  "model_size_mb": size_mb}


def safe_div(a, b):
    return float(a / b) if b else float("nan")


def compute_metrics(y_true, y_pred, positive_code):
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    p, q = positive_code, 1 - positive_code
    tp, fn, fp, tn = cm[p, p], cm[p, q], cm[q, p], cm[q, q]
    rec_pos, rec_neg = safe_div(tp, tp + fn), safe_div(tn, tn + fp)
    prec_pos, prec_neg = safe_div(tp, tp + fp), safe_div(tn, tn + fn)
    f1_pos = safe_div(2 * prec_pos * rec_pos, prec_pos + rec_pos) if tp else 0.0
    f1_neg = safe_div(2 * prec_neg * rec_neg, prec_neg + rec_neg) if tn else 0.0
    weights = (tp + fn, tn + fp)
    return {
        "accuracy": safe_div(tp + tn, cm.sum()),
        "macro_f1": float(np.nanmean([f1_pos, f1_neg])),
        "weighted_f1": safe_div(f1_pos * weights[0] + f1_neg * weights[1], sum(weights)),
        "anomaly_recall": rec_pos, "normal_recall": rec_neg,
        "anomaly_precision": prec_pos, "normal_precision": prec_neg,
        "false_positive_rate": safe_div(fp, fp + tn),
        "confusion_matrix": cm.tolist(),
    }


# ----------------------------------------------------------------------- splits

def random_split(y, seed):
    return train_test_split(np.arange(len(y)), test_size=0.2, stratify=y, random_state=seed)


def group_split(y, group_values, seed):
    codes = pd.factorize(pd.Series(group_values).fillna("__missing__").astype(str))[0]
    sizes = np.bincount(codes)
    if sizes.max() == 1:
        return None, None, "every group has exactly one row, so a group split equals a random split"
    if len(sizes) < 20:
        return None, None, f"only {len(sizes)} groups, too few for a stable 80/20 group split"
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    tr, te = next(sgkf.split(np.zeros(len(y)), y, codes))
    if np.intersect1d(codes[tr], codes[te]).size:
        return None, None, "group overlap detected between train and test"
    return tr, te, None


def time_split(times, y):
    valid = times.notna().values
    rate = float(valid.mean())
    if rate < 0.99:
        return None, None, f"only {rate:.1%} of timestamps parse, chronological split not reliable", {}
    pos = np.flatnonzero(valid)
    order = pos[np.argsort(times.values[pos], kind="stable")]
    cut = int(0.8 * len(order))
    tr, te = order[:cut], order[cut:]
    info = {"rows_dropped_unparsable_time": int((~valid).sum()),
            "train_time_range": [str(times.iloc[tr].min()), str(times.iloc[tr].max())],
            "test_time_range": [str(times.iloc[te].min()), str(times.iloc[te].max())]}
    if times.iloc[tr].max() > times.iloc[te].min():
        return None, None, "train period overlaps test period", info
    return tr, te, None, info


# ------------------------------------------------------------------ experiments

def class_counts(y_codes, idx, classes):
    c = np.bincount(y_codes[idx], minlength=2)
    return {classes[0]: int(c[0]), classes[1]: int(c[1])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default=str(ROOT / "data" / "raw"))
    ap.add_argument("--out-dir", default=str(ROOT / "results" / "leakage"))
    ap.add_argument("--seeds", type=int, nargs="+", default=[42, 43, 44, 45, 46])
    ap.add_argument("--experiments", nargs="+", default=ALL_EXPERIMENTS, choices=ALL_EXPERIMENTS)
    ap.add_argument("--extra-id-cols", nargs="*", default=[], help="Additional columns treated as identifiers")
    ap.add_argument("--positive-class", default="Anomaly")
    ap.add_argument("--n-jobs", type=int, default=2)
    ap.add_argument("--max-rows", type=int, default=None, help="Debug only: do NOT use for paper results")
    ap.add_argument("--no-model-size", action="store_true")
    ap.add_argument("--audit-only", action="store_true")
    a = ap.parse_args()

    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    path, df = load_dataset(Path(a.data_dir))
    if a.max_rows:
        df = df.sample(n=min(len(df), a.max_rows), random_state=42)
    X_full, y_str = clean(df)
    del df
    X_full = X_full.reset_index(drop=True)
    y_str = y_str.reset_index(drop=True)

    classes = sorted(y_str.unique().tolist())
    if len(classes) != 2:
        raise ValueError(f"Expected a binary label, found {classes}")
    positive = next((c for c in classes if c.casefold() == a.positive_class.casefold()), None)
    if positive is None:
        raise ValueError(f"Positive class {a.positive_class!r} not found in {classes}")
    positive_code = classes.index(positive)
    y_all = y_str.map({c: i for i, c in enumerate(classes)}).values.astype(int)

    id_cols = find_id_cols(X_full.columns, a.extra_id_cols)
    meta = {"source_file": path.name, "source_sha256": sha256_of(path), "source_bytes": path.stat().st_size,
            "debug_row_limit": a.max_rows, "label_classes": classes, "positive_class": positive}
    audit = run_audit(X_full, y_str, id_cols, meta)
    (out / "audit.json").write_text(json.dumps(audit, indent=2))
    print(json.dumps({k: audit[k] for k in ["rows", "class_counts", "exact_duplicate_full_records",
                                            "exact_duplicate_predictor_rows",
                                            "identifier_columns_found"]}, indent=2))
    config = {"python": sys.version.split()[0], "platform": platform.platform(),
              "numpy": np.__version__, "pandas": pd.__version__, "scikit_learn": sklearn.__version__,
              "seeds": a.seeds, "n_jobs": a.n_jobs,
              "model": "RandomForest(n_estimators=50, max_depth=15, min_samples_leaf=4, max_features=sqrt)",
              "feature_selection": "SelectKBest(f_classif), k=min(70, encoded features)",
              "split": "80/20", "recorded_baseline_for_comparison": RECORDED_BASELINE}
    (out / "run_config.json").write_text(json.dumps(config, indent=2))
    if a.audit_only:
        print(f"Audit saved to {out / 'audit.json'}")
        return

    # ---- build the datasets for each experiment
    reduced = X_full.drop(columns=id_cols)
    keep_full = ~X_full.assign(__label__=y_all).duplicated().values        # B
    keep_red = ~reduced.assign(__label__=y_all).duplicated().values        # C2
    all_idx = np.arange(len(X_full))

    def pos_of(mask):
        return np.flatnonzero(mask)

    datasets = {
        "A": (X_full, all_idx), "A_noid": (reduced, all_idx),
        "B": (X_full, pos_of(keep_full)), "C": (reduced, pos_of(keep_full)),
        "C2": (reduced, pos_of(keep_red)),
        "D1": (reduced, pos_of(keep_red)), "D2": (reduced, pos_of(keep_red)),
        "D3": (reduced, pos_of(keep_red)),
    }
    group_col = {"D1": next((c for c in id_cols if norm(c) == "flowid"), None),
                 "D2": next((c for c in id_cols if norm(c) in ("srcip", "sourceip")), None)}
    time_col = next((c for c in id_cols if norm(c) == "timestamp"), None)

    records, skipped = [], {}
    per_run_path = out / "per_run.csv"

    for exp in a.experiments:
        Xsrc, rows = datasets[exp]
        X = Xsrc.iloc[rows].reset_index(drop=True)
        y = y_all[rows]
        origin = X_full.iloc[rows].reset_index(drop=True)   # for group and time columns
        print(f"\n=== {exp}: {DESCRIPTIONS[exp]} ({len(X):,} rows, {X.shape[1]} features)")
        for seed in a.seeds:
            extra = {}
            reason = None
            if exp in ("D1", "D2"):
                col = group_col[exp]
                if col is None:
                    tr = te = None
                    reason = "grouping column not found in the dataset"
                else:
                    tr, te, reason = group_split(y, origin[col].values, seed)
                    extra["group_column"] = col
            elif exp == "D3":
                if time_col is None:
                    tr = te = None
                    reason = "no Timestamp column found"
                else:
                    times = pd.to_datetime(origin[time_col], errors="coerce", dayfirst=True)
                    tr, te, reason, info = time_split(times, y)
                    extra.update(info)
            else:
                tr, te = random_split(y, seed)
            if reason is None and (len(np.unique(y[tr])) < 2 or len(np.unique(y[te])) < 2):
                reason = "train or test split lacks one of the two classes"
            if reason:
                print(f"  seed {seed}: SKIPPED ({reason})")
                skipped.setdefault(exp, reason)
                continue
            pred, timing = fit_eval(X.iloc[tr], y[tr], X.iloc[te], y[te], seed, a.n_jobs, not a.no_model_size)
            m = compute_metrics(y[te], pred, positive_code)
            rec = {"experiment": exp, "description": DESCRIPTIONS[exp], "seed": seed,
                   "rows_total": len(X), "features": X.shape[1], "train_rows": len(tr), "test_rows": len(te),
                   "train_class_counts": json.dumps(class_counts(y, tr, classes)),
                   "test_class_counts": json.dumps(class_counts(y, te, classes)),
                   **{k: v for k, v in m.items() if k != "confusion_matrix"},
                   "confusion_matrix": json.dumps(m["confusion_matrix"]),
                   **timing, "extra": json.dumps(extra)}
            records.append(rec)
            pd.DataFrame(records).to_csv(per_run_path, index=False)
            print(f"  seed {seed}: acc={m['accuracy']:.4f} macroF1={m['macro_f1']:.4f} "
                  f"normal_recall={m['normal_recall']:.4f} FPR={m['false_positive_rate']:.4f}")
            if exp == "A" and seed == 42 and not a.max_rows:
                config["baseline_reproduction"] = {
                    "accuracy_diff_vs_recorded": m["accuracy"] - RECORDED_BASELINE["accuracy"],
                    "macro_f1_diff_vs_recorded": m["macro_f1"] - RECORDED_BASELINE["macro_f1"]}
                (out / "run_config.json").write_text(json.dumps(config, indent=2))

    if not records:
        print("No experiment produced results.")
        (out / "skipped.json").write_text(json.dumps(skipped, indent=2))
        return
    write_summary(pd.DataFrame(records), skipped, out)
    print(f"\nResults saved to {out}")


# ---------------------------------------------------------------------- summary

METRICS = ["accuracy", "macro_f1", "normal_recall", "anomaly_recall", "false_positive_rate"]


def write_summary(runs, skipped, out):
    rows = []
    base = runs[runs.experiment == "A"]["macro_f1"].mean() if (runs.experiment == "A").any() else np.nan
    for exp, g in runs.groupby("experiment", sort=False):
        row = {"experiment": exp, "description": g["description"].iloc[0], "runs": len(g),
               "features": int(g["features"].iloc[0]), "train_rows": int(g["train_rows"].mean()),
               "test_rows": int(g["test_rows"].mean())}
        for m in METRICS + ["weighted_f1", "anomaly_precision", "normal_precision"]:
            row[m + "_mean"] = g[m].mean()
            row[m + "_std"] = g[m].std(ddof=1) if len(g) > 1 else 0.0
        row["macro_f1_change_vs_A"] = row["macro_f1_mean"] - base
        for m in ["train_seconds", "inference_ms_per_1000_rows", "model_size_mb"]:
            row[m + "_mean"] = g[m].mean()
        rows.append(row)
    s = pd.DataFrame(rows)
    s.to_csv(out / "summary.csv", index=False)
    (out / "skipped.json").write_text(json.dumps(skipped, indent=2))

    def pm(r, m, digits=4):
        return f"{r[m + '_mean']:.{digits}f} ± {r[m + '_std']:.{digits}f}"

    lines = ["| Exp | Setting | Features | Train | Test | Accuracy | Macro F1 | Normal recall | Anomaly recall | FPR |",
             "|---|---|---:|---:|---:|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['experiment']} | {r['description']} | {r['features']} | {r['train_rows']:,} | "
                     f"{r['test_rows']:,} | {pm(r, 'accuracy')} | {pm(r, 'macro_f1')} | {pm(r, 'normal_recall')} | "
                     f"{pm(r, 'anomaly_recall')} | {pm(r, 'false_positive_rate')} |")
    if skipped:
        lines += ["", "Skipped experiments:"] + [f"- {k}: {v}" for k, v in skipped.items()]
    (out / "summary.md").write_text("\n".join(lines) + "\n")

    tex = [r"\begin{tabular}{llrrrccccc}", r"\toprule",
           r"Exp. & Setting & Feat. & Train & Test & Acc. & Macro F1 & Norm. rec. & Anom. rec. & FPR \\", r"\midrule"]
    for r in rows:
        tex.append(" & ".join([r["experiment"].replace("_", r"\_"), r["description"].replace("_", r"\_"),
                               str(r["features"]), f"{r['train_rows']:,}".replace(",", r"\,"),
                               f"{r['test_rows']:,}".replace(",", r"\,"),
                               pm(r, "accuracy").replace("±", r"$\pm$"), pm(r, "macro_f1").replace("±", r"$\pm$"),
                               pm(r, "normal_recall").replace("±", r"$\pm$"),
                               pm(r, "anomaly_recall").replace("±", r"$\pm$"),
                               pm(r, "false_positive_rate").replace("±", r"$\pm$")]) + r" \\")
    tex += [r"\bottomrule", r"\end{tabular}"]
    (out / "summary_table.tex").write_text("\n".join(tex) + "\n")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 3.2))
        ax.bar(s["experiment"], s["macro_f1_mean"], yerr=s["macro_f1_std"], color="0.4", capsize=3)
        lo = max(0.0, float(s["macro_f1_mean"].min()) - 0.05)
        ax.set_ylim(lo, 1.0)
        ax.set_ylabel("Macro F1")
        ax.set_xlabel("Experiment")
        fig.tight_layout()
        fig.savefig(out / "macro_f1_by_experiment.pdf")
        fig.savefig(out / "macro_f1_by_experiment.png", dpi=200)
    except Exception as exc:  # plotting is optional
        print("Plot skipped:", exc)


if __name__ == "__main__":
    main()
