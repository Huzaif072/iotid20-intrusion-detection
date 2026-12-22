"""Regenerates dataset/DATA_DICTIONARY.md.

Statistics (type, range, mean, distinct values, non-finite count) are computed from the FULL
IoTID20 CSV. The wording of each description is written by hand below, following the naming
convention of CICFlowMeter-style flow features. It is NOT copied from the dataset authors'
documentation, so check it against the original paper before quoting it.

Usage: python dataset/make_data_dictionary.py [--raw CSV] [--out MD]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
IDENTIFIERS = {"Flow_ID", "Src_IP", "Dst_IP", "Timestamp"}  # same set the leakage study removes
TARGETS = {"Label": "binary target", "Cat": "attack category (5 classes)", "Sub_Cat": "attack sub-category (9 classes)"}

# (group, description). Directions: Fwd = from the flow initiator, Bwd = reply direction.
D: dict[str, tuple[str, str]] = {
    "Flow_ID": ("Identification", "Text key of the flow: the two endpoint IPs, two port numbers and the protocol number joined by '-'. The endpoint order can differ from the Src/Dst columns (observed in the sample)."),
    "Src_IP": ("Identification", "Source IP address."),
    "Src_Port": ("Identification", "Source port number."),
    "Dst_IP": ("Identification", "Destination IP address."),
    "Dst_Port": ("Identification", "Destination port number."),
    "Protocol": ("Identification", "IP protocol number (6 = TCP, 17 = UDP, 0 = HOPOPT)."),
    "Timestamp": ("Identification", "Start time of the flow, text in dd/mm/yyyy hh:mm:ss AM/PM format."),
    "Flow_Duration": ("Volume and rate", "Duration of the flow (capture-tool time unit, microseconds in CICFlowMeter)."),
    "Tot_Fwd_Pkts": ("Volume and rate", "Number of packets in the forward direction."),
    "Tot_Bwd_Pkts": ("Volume and rate", "Number of packets in the backward direction."),
    "TotLen_Fwd_Pkts": ("Volume and rate", "Total payload bytes in forward packets."),
    "TotLen_Bwd_Pkts": ("Volume and rate", "Total payload bytes in backward packets."),
    "Flow_Byts/s": ("Volume and rate", "Flow rate in bytes per second."),
    "Flow_Pkts/s": ("Volume and rate", "Flow rate in packets per second."),
    "Fwd_Pkts/s": ("Volume and rate", "Forward packets per second."),
    "Bwd_Pkts/s": ("Volume and rate", "Backward packets per second."),
    "Fwd_Header_Len": ("Volume and rate", "Total bytes of headers in the forward direction."),
    "Bwd_Header_Len": ("Volume and rate", "Total bytes of headers in the backward direction."),
    "Down/Up_Ratio": ("Volume and rate", "Ratio of backward (download) to forward (upload) traffic."),
    "Pkt_Size_Avg": ("Packet length", "Average packet size in the flow."),
    "Fwd_Seg_Size_Avg": ("Packet length", "Average segment size in the forward direction."),
    "Bwd_Seg_Size_Avg": ("Packet length", "Average segment size in the backward direction."),
    "Fwd_Seg_Size_Min": ("Packet length", "Minimum segment size observed in the forward direction."),
    "Fwd_Act_Data_Pkts": ("Packet length", "Forward packets that carry at least one byte of payload."),
    "Init_Fwd_Win_Byts": ("TCP window", "Bytes in the initial TCP window, forward direction."),
    "Init_Bwd_Win_Byts": ("TCP window", "Bytes in the initial TCP window, backward direction."),
    "CWE_Flag_Count": ("TCP flags", "Count for the congestion-window flag. The file names it CWE; in CICFlowMeter this column is the CWR flag."),
    "Label": ("Target", "Binary class: Normal or Anomaly."),
    "Cat": ("Target", "Attack category: Normal, DoS, Mirai, MITM ARP Spoofing or Scan."),
    "Sub_Cat": ("Target", "Attack sub-category (9 classes, for example Mirai-UDP Flooding)."),
}
for side, word in (("Fwd", "forward"), ("Bwd", "backward")):
    for stat, w in (("Max", "maximum"), ("Min", "minimum"), ("Mean", "mean"), ("Std", "standard deviation")):
        D[f"{side}_Pkt_Len_{stat}"] = ("Packet length", f"{w.capitalize()} packet length in the {word} direction.")
for stat, w in (("Min", "minimum"), ("Max", "maximum"), ("Mean", "mean"), ("Std", "standard deviation"), ("Var", "variance")):
    D[f"Pkt_Len_{stat}"] = ("Packet length", f"{w.capitalize()} packet length over the whole flow.")
for stat, w in (("Mean", "mean"), ("Std", "standard deviation"), ("Max", "maximum"), ("Min", "minimum")):
    D[f"Flow_IAT_{stat}"] = ("Inter-arrival time", f"{w.capitalize()} time between two consecutive packets of the flow.")
    for side, word in (("Fwd", "forward"), ("Bwd", "backward")):
        D[f"{side}_IAT_{stat}"] = ("Inter-arrival time", f"{w.capitalize()} time between two consecutive {word} packets.")
    D[f"Active_{stat}"] = ("Active / idle time", f"{w.capitalize()} time the flow was active before going idle.")
    D[f"Idle_{stat}"] = ("Active / idle time", f"{w.capitalize()} time the flow was idle before becoming active.")
for side, word in (("Fwd", "forward"), ("Bwd", "backward")):
    D[f"{side}_IAT_Tot"] = ("Inter-arrival time", f"Total time between {word} packets.")
    D[f"{side}_PSH_Flags"] = ("TCP flags", f"Number of times the PSH flag was set in {word} packets.")
    D[f"{side}_URG_Flags"] = ("TCP flags", f"Number of times the URG flag was set in {word} packets.")
    D[f"{side}_Byts/b_Avg"] = ("Bulk transfer", f"Average bytes per bulk in the {word} direction.")
    D[f"{side}_Pkts/b_Avg"] = ("Bulk transfer", f"Average packets per bulk in the {word} direction.")
    D[f"{side}_Blk_Rate_Avg"] = ("Bulk transfer", f"Average bulk rate in the {word} direction.")
    D[f"Subflow_{side}_Pkts"] = ("Subflow", f"Average packets per subflow, {word} direction.")
    D[f"Subflow_{side}_Byts"] = ("Subflow", f"Average bytes per subflow, {word} direction.")
for flag in ("FIN", "SYN", "RST", "PSH", "ACK", "URG", "ECE"):
    D[f"{flag}_Flag_Cnt"] = ("TCP flags", f"Number of packets with the {flag} flag set.")


def role(col: str) -> str:
    if col in TARGETS:
        return "target (never a predictor)"
    return "identifier (removed in the leakage study)" if col in IDENTIFIERS else "feature"


def build(raw: pd.DataFrame) -> str:
    cols = list(raw.columns)
    missing = [c for c in cols if c not in D]
    if missing:
        raise SystemExit(f"No description written for: {missing}")
    stale = [c for c in D if c not in cols]
    if stale:
        raise SystemExit(f"Descriptions for columns that do not exist: {stale}")

    lines = [
        "# IoTID20 data dictionary",
        "",
        f"Columns: **{len(cols)}** = 83 candidate features + 3 targets (`Label`, `Cat`, `Sub_Cat`). "
        f"Rows in the full file: **{len(raw):,}**.",
        "",
        "- Statistics come from the **full** CSV, not from the committed sample. "
        "`non-finite` counts values that are +/-infinity or missing.",
        "- Descriptions follow CICFlowMeter-style naming and were written for this project. "
        "They are not copied from the dataset authors' documentation; verify them before quoting. "
        "Time units are those of the capture tool (microseconds in CICFlowMeter).",
        "- Regenerate with `python dataset/make_data_dictionary.py`.",
        "",
        "| # | Column | Group | Role | Type | Min | Max | Mean | Distinct | Non-finite | Description |",
        "|---:|---|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for i, c in enumerate(cols, 1):
        s = raw[c]
        group, desc = D[c]
        if pd.api.types.is_numeric_dtype(s):
            finite = s.replace([np.inf, -np.inf], np.nan)
            nonfinite = int(finite.isna().sum())
            f = finite.dropna()
            fmt = lambda v: f"{v:.6g}"  # noqa: E731
            stats = [fmt(f.min()), fmt(f.max()), fmt(f.mean())]
            kind = "integer" if pd.api.types.is_integer_dtype(s) else "float"
        else:
            nonfinite = int(s.isna().sum())
            stats = ["", "", ""]
            kind = "text"
        lines.append(
            f"| {i} | `{c}` | {group} | {role(c)} | {kind} | {stats[0]} | {stats[1]} | {stats[2]} | "
            f"{s.nunique():,} | {nonfinite:,} | {desc} |"
        )
    lines += ["", "## Target classes (full file)", ""]
    for col in ("Label", "Cat", "Sub_Cat"):
        lines += [f"**{col}**", "", "| Value | Rows |", "|---|---:|"]
        lines += [f"| {k} | {v:,} |" for k, v in raw[col].value_counts().items()]
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=ROOT / "data" / "raw" / "IoT Network Intrusion Dataset.csv")
    ap.add_argument("--out", type=Path, default=ROOT / "dataset" / "DATA_DICTIONARY.md")
    a = ap.parse_args()
    a.out.write_text(build(pd.read_csv(a.raw, low_memory=False)) + "\n", encoding="utf-8")
    print(f"Wrote {a.out}")
