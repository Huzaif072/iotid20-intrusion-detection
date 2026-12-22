"""Builds a tiny SYNTHETIC model bundle for CI integration tests.

It has the same bundle structure as scripts/train_model.py (pipeline, features, kinds,
categories, label_classes, task, model_version) but is trained on random data with 4 made-up
features. It exists only so the integration/E2E pipeline can exercise PHP -> ML service wiring
without the 308 MB IoTID20 dataset. It makes NO claim about detection performance.

Usage: python scripts/make_ci_model.py OUTPUT_DIR
Writes OUTPUT_DIR/model_bundle.joblib and OUTPUT_DIR/test_payload.json
"""
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURES = ["Flow_Duration", "Tot_Fwd_Pkts", "Pkt_Len_Mean", "Protocol"]


def main(out: Path) -> None:
    rng = np.random.default_rng(42)
    n = 400
    X = pd.DataFrame({
        "Flow_Duration": rng.exponential(1000, n),
        "Tot_Fwd_Pkts": rng.integers(1, 200, n).astype(float),
        "Pkt_Len_Mean": rng.normal(300, 80, n),
        "Protocol": rng.choice(["TCP", "UDP", "ICMP"], n),
    })
    y = (X["Tot_Fwd_Pkts"] > 100).astype(int)  # 0 = Anomaly, 1 = Normal (alphabetical, like the real label encoder)
    pre = ColumnTransformer([
        ("numeric", StandardScaler(), ["Flow_Duration", "Tot_Fwd_Pkts", "Pkt_Len_Mean"]),
        ("categorical", OneHotEncoder(handle_unknown="ignore"), ["Protocol"]),
    ])
    pipe = Pipeline([("preprocess", pre), ("model", RandomForestClassifier(n_estimators=10, random_state=42))])
    pipe.fit(X, y)

    bundle = {
        "pipeline": pipe,
        "features": FEATURES,
        "kinds": {"Flow_Duration": "number", "Tot_Fwd_Pkts": "number", "Pkt_Len_Mean": "number", "Protocol": "category"},
        "categories": {"Protocol": ["ICMP", "TCP", "UDP"]},
        "label_classes": ["Anomaly", "Normal"],
        "task": "classification",
        "model_version": "ci-synthetic",
    }
    out.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, out / "model_bundle.joblib", compress=3)
    payload = {"Flow_Duration": 1200.5, "Tot_Fwd_Pkts": 150.0, "Pkt_Len_Mean": 310.2, "Protocol": "TCP"}
    (out / "test_payload.json").write_text(json.dumps(payload, indent=2))
    print(f"Wrote synthetic CI model to {out}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
