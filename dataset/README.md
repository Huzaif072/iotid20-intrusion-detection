# Dataset: IoTID20

| | |
|---|---|
| Name | IoTID20 (IoT Intrusion Dataset 2020), flow-level CSV |
| Source used | [Kaggle: rohulaminlabid/iotid20-dataset](https://www.kaggle.com/datasets/rohulaminlabid/iotid20-dataset), file `IoT Network Intrusion Dataset.csv` (308 MB) |
| Original publication | I. Ullah and Q. H. Mahmoud, "A Scheme for Generating a Dataset for Anomalous Activity Detection in IoT Networks", *Canadian Conference on Artificial Intelligence*, 2020, pp. 508-520 (entry copied from the paper's `refs.bib`; verify it before submission) |
| Licence | Not verified here. Check the Kaggle page and the original publication before redistributing the full file. This repository commits only a 5,000-row sample. |
| Full file | **625,783 rows x 86 columns** (83 candidate features + `Label`, `Cat`, `Sub_Cat`) |

The full file is over 100 MB, so it is **not** in Git. The brief allows a documented sample subset instead.

## Contents of this folder

| File | Purpose |
|---|---|
| `iotid20_sample.csv` | The committed sample: 5,000 rows, 2.5 MB, original 86 columns |
| `DATA_DICTIONARY.md` | All 86 columns: group, role, type, range, mean, distinct values, description |
| `preprocess.py` | `sample` (draw the sample) and `clean` (training-time cleaning) |
| `make_data_dictionary.py` | Regenerates the data dictionary from the full file |
| `test_dataset.py` | pytest checks on the sample and the script (run in `ml-service-ci.yml`) |

## The sample

Drawn by `python dataset/preprocess.py sample` (seed 42). Re-running it on the full file reproduces `iotid20_sample.csv` byte for byte.

1. Rows whose 83 input features duplicate another row are removed first. This is the definition the leakage audit uses: **214,078 of 625,783 rows (34.2 %)** are such duplicates. (Comparing all 86 columns, including `Cat` and `Sub_Cat`, finds 164,087.)
2. 2,500 `Normal` rows are drawn at random.
3. 2,500 `Anomaly` rows are drawn, spread evenly over the 8 attack sub-categories (312 or 313 each).

| Label | Rows | | Sub_Cat | Rows |
|---|---:|---|---|---:|
| Normal | 2,500 | | Normal | 2,500 |
| Anomaly | 2,500 | | DoS-Synflooding, MITM ARP Spoofing, Mirai-HTTP Flooding, Mirai-Ackflooding | 313 each |
| | | | Scan Port OS, Mirai-UDP Flooding, Scan Hostport, Mirai-Hostbruteforceg | 312 each |

Full-file class balance for comparison: 585,710 `Anomaly` (93.6 %) and 40,073 `Normal` (6.4 %).

**What the sample is for:** demonstrating the pipeline, giving the repository a runnable dataset, and testing the preprocessing script. **What it is not for:** reproducing or comparing accuracy figures. It is balanced and deduplicated, so it does not follow the real class distribution, and results on it say nothing about the full dataset.

## Preprocessing

`python dataset/preprocess.py clean --input dataset/iotid20_sample.csv --output cleaned.csv` calls `clean()` from `scripts/train_model.py`, the same function the deployed model and the leakage experiments use. Steps and reasons:

| Step | Reason |
|---|---|
| +/-infinity becomes NaN (736 such values in the full file) | Rate features divide by zero durations; models cannot ingest infinity |
| Drop rows with no `Label` | No target, no supervised example |
| Drop `Label`, `Cat`, `Sub_Cat` from the predictors | Target leakage |
| Drop all-empty columns | Nothing to learn |
| Convert columns that are over 98 % numeric text to numbers | Keeps numeric features numeric |

**Left out on purpose:** imputation, scaling, one-hot encoding and feature selection. They learn statistics from data, so they are fitted inside the model pipeline on the training split only. Applying them to the whole file here would let test rows influence training.

## Known issues (relevant to the research gap)

- **Duplicates.** 214,078 of 625,783 rows (34.2 %) repeat the input features of another row (`results/leakage/audit.json`). With a random split, copies of a row land in both train and test.
- **Identifier columns.** `Flow_ID`, `Src_IP`, `Dst_IP` and `Timestamp` identify a flow or a moment in the capture rather than describe behaviour. The leakage experiments in `results/leakage/` measure what happens when they are removed (83 features become 79).
- **Row count.** The base paper reports about 625,415 records; the Kaggle file has 625,783.

## Getting the full dataset

```bash
pip install kagglehub          # needs a Kaggle account / API credentials
python scripts/download_dataset.py     # writes data/raw/*.csv (git-ignored)
python dataset/preprocess.py sample    # optional: rebuild the sample
python dataset/make_data_dictionary.py # optional: rebuild the dictionary
```
