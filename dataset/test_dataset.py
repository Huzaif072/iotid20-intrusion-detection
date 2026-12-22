"""Checks on the committed sample and the preprocessing script (no full dataset needed)."""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dataset"))
import preprocess  # noqa: E402

SAMPLE = ROOT / "dataset" / "iotid20_sample.csv"
DICTIONARY = ROOT / "dataset" / "DATA_DICTIONARY.md"
SCHEMA = ROOT / "frontend" / "src" / "app" / "feature-schema.json"


@pytest.fixture(scope="module")
def sample() -> pd.DataFrame:
    return pd.read_csv(SAMPLE, low_memory=False)


def test_sample_is_small_enough_to_commit():
    assert SAMPLE.stat().st_size < 100 * 1024 * 1024


def test_sample_contains_both_classes_and_every_sub_category(sample):
    assert set(sample["Label"]) == {"Normal", "Anomaly"}
    assert sample["Label"].value_counts().min() >= 1000
    assert sample["Sub_Cat"].nunique() == 9
    assert sample["Cat"].nunique() == 5


def test_sample_columns_are_the_original_86_and_cover_the_model_features(sample):
    assert sample.shape[1] == 86
    features = [f["name"] for f in json.loads(SCHEMA.read_text())]
    assert len(features) == 83
    assert set(features) | {"Label", "Cat", "Sub_Cat"} == set(sample.columns)


def test_sample_has_no_duplicate_rows_and_no_missing_labels(sample):
    assert not sample.duplicated().any()
    features = [c for c in sample.columns if c not in ("Label", "Cat", "Sub_Cat")]
    assert not sample.duplicated(subset=features).any()  # no repeated predictors either
    assert sample["Label"].notna().all()


def test_every_column_is_documented():
    text = DICTIONARY.read_text()
    cols = pd.read_csv(SAMPLE, nrows=0).columns
    assert all(f"`{c}`" in text for c in cols)


def test_sampling_is_deterministic():
    raw = pd.read_csv(SAMPLE, low_memory=False)  # small stand-in "raw" file
    a = preprocess.make_sample(raw, 200, seed=1)
    b = preprocess.make_sample(raw, 200, seed=1)
    assert hashlib.sha256(a.to_csv().encode()).digest() == hashlib.sha256(b.to_csv().encode()).digest()
    assert list(a["Label"].value_counts()) == [100, 100]


def test_make_sample_rejects_bad_sizes(sample):
    with pytest.raises(ValueError):
        preprocess.make_sample(sample, 7, seed=1)


def test_clean_drops_targets_and_infinities(sample):
    X, y = preprocess.clean(sample)
    assert not {"Label", "Cat", "Sub_Cat"} & set(X.columns)
    assert X.shape[1] == 83 and len(y) == len(X)
    assert not X.select_dtypes("number").isin([float("inf"), float("-inf")]).any().any()
