# IoTID20 Intrusion Detection: Duplicates, Identifiers and a Multi-Technology DevOps Pipeline

[![Backend CI](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/frontend-ci.yml)
[![Integration E2E](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/integration-e2e.yml/badge.svg)](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/workflows/integration-e2e.yml)

**DevOps and Reproducible Research capstone** · BSSE Semester VII (Fall 2026)
**Student:** Muhammad Huzaif Amir (232006, BSSE-F-23-B) · **Repository:** https://github.com/Huzaif072/iotid20-intrusion-detection

A research prototype for binary IoT network intrusion detection. A scikit-learn Random Forest is served by a Flask ML service, orchestrated by a PHP REST API (user accounts, prediction history) and used through an Angular web interface. The stack is containerised with Docker Compose, tested by three GitHub Actions pipelines and deployable to AWS EC2, with Ansible managing the running containers.

**Contents**
1. [Research contribution and dataset](#1-research-contribution-and-dataset)
2. [Multi-technology architecture](#2-multi-technology-architecture)
3. [Local and Docker Compose guide](#3-local-and-docker-compose-guide)
4. [Decoupled and combined CI/CD evidence](#4-decoupled-and-combined-cicd-evidence)
5. [AWS EC2 and Ansible proof of work](#5-aws-ec2-and-ansible-proof-of-work)
6. [Research manuscript and citation](#6-research-manuscript-and-citation)
7. [Repository layout, testing and limitations](#7-repository-layout-testing-and-limitations)

> **Status of this document.** Items marked **TODO** need evidence only the author can produce (screenshots, a live AWS deployment, the compiled manuscript). Nothing marked TODO has been done yet, and nothing in this file claims otherwise.

---

## 1. Research contribution and dataset

### Title
*Evaluating the Impact of Duplicate Records and Identifier-Based Features on IoTID20 Intrusion Detection Performance*

### Problem statement
Accuracies reported for IoTID20 are very high, but they are usually measured with a stratified random split of individual flow records. That can overstate generalisation if duplicate or related flows land in both the training and test sets, or if identifying fields (`Flow_ID`, `Src_IP`, `Dst_IP`, `Timestamp`) carry label information. This project measures those effects instead of assuming them. It does not claim the baseline paper ignored leakage, and it does not claim that removing identifiers must lower or raise accuracy.

### Baseline paper
U. A. Zaki, M. U. Yaseen, M. Imran and M. Kazim, "Attention-Enhanced Hybrid Deep Learning for Intrusion Detection in IoT Networks," *IET Networks*, vol. 15, no. 1, e70037, 2026. DOI: [10.1049/ntw2.70037](https://doi.org/10.1049/ntw2.70037).

The paper proposes a CNN-GRU-attention model and reports 1.0000 binary accuracy on IoTID20. **This repository does not reproduce that model.** The deployed model is a Random Forest baseline, and the leakage experiments use it too. Results here must not be compared with the paper's numbers as if they were the same experiment.

### Contribution
The selected research gap (`IoTID20_Selected_Research_Gap.txt`) is a controlled measurement of how exact duplicates and identifier features affect Random Forest performance under conventional and leakage-aware evaluation, plus the engineering needed to make the work reproducible and deployable (this repository).

> **TODO (author):** confirm that the instructor approved this contribution, and record when.

### Dataset
| | |
|---|---|
| Name | IoTID20, flow-level CSV (`IoT Network Intrusion Dataset.csv`, 308,528,901 bytes) |
| Source | [Kaggle: rohulaminlabid/iotid20-dataset](https://www.kaggle.com/datasets/rohulaminlabid/iotid20-dataset) (original publication: Ullah and Mahmoud, 2020; see [`dataset/README.md`](dataset/README.md)) |
| Size | 625,783 rows, 86 columns: 83 input features plus `Label`, `Cat`, `Sub_Cat` |
| Binary target | `Label`: Anomaly 585,710 (93.6 %), Normal 40,073 (6.4 %) |
| File SHA-256 | `2b4df767b8fb0986cfb3f819ec13c4237e27789d4764de111ab0292758cc3749` |
| In this repository | A documented **5,000-row balanced sample** with both classes, a data dictionary and the preprocessing script: [`dataset/`](dataset/). The full file is over 100 MB and is not committed. |

Dataset audit (`results/leakage/audit.json`):
- 214,078 rows (34.2 %) repeat the input features of another row; 364,360 once the four identifier columns are removed.
- No identical feature vectors carry conflicting labels.
- 736 infinite values (treated as missing during cleaning).
- All 40,073 Normal rows were captured in one five-minute session (2019-05-20) that precedes every Anomaly row, so a chronological train/test split is impossible (`results/leakage/time_diagnostic.txt`).

### Empirical evaluation
**Deployed baseline** (Random Forest, 50 trees, depth 15, ANOVA `SelectKBest` with up to 70 encoded features, stratified 80/20 split, seed 42, 500,626 train / 125,157 test rows): accuracy 0.998666, weighted F1 0.998659, macro F1 0.994380. A random record-level split like this may be optimistic, which is the reason for the experiments below.

**Leakage experiments** (`scripts/leakage_experiments.py`, full results in `results/leakage/`). Mean ± standard deviation over five seeds (42 to 46):

| Exp | Setting | Features | Train | Test | Accuracy | Macro F1 | Normal recall | Anomaly recall | FPR |
|---|---|---:|---:|---:|---|---|---|---|---|
| A | All rows, identifiers kept, random split | 83 | 500,626 | 125,157 | 0.9987 ± 0.0001 | 0.9945 ± 0.0005 | 0.9798 ± 0.0020 | 1.0000 ± 0.0000 | 0.0202 ± 0.0020 |
| A_noid | All rows, identifiers removed, random split | 79 | 500,626 | 125,157 | 0.9977 ± 0.0002 | 0.9900 ± 0.0008 | 0.9640 ± 0.0033 | 1.0000 ± 0.0000 | 0.0360 ± 0.0033 |
| B | Deduplicated, identifiers kept, random split | 83 | 329,364 | 82,341 | 0.9981 ± 0.0002 | 0.9945 ± 0.0005 | 0.9804 ± 0.0019 | 1.0000 ± 0.0000 | 0.0196 ± 0.0019 |
| C | Deduplicated, identifiers removed, random split | 79 | 329,364 | 82,341 | 0.9971 ± 0.0002 | 0.9913 ± 0.0005 | 0.9701 ± 0.0017 | 0.9999 ± 0.0000 | 0.0299 ± 0.0017 |
| C2 | Deduplicated in reduced space, identifiers removed, random split | 79 | 209,138 | 52,285 | 0.9950 ± 0.0003 | 0.9865 ± 0.0009 | 0.9548 ± 0.0035 | 0.9998 ± 0.0001 | 0.0452 ± 0.0035 |
| D1 | C2 data, group split by `Flow_ID` | 79 | 204,760 | 56,662 | 0.9229 ± 0.0074 | 0.9099 ± 0.0047 | 0.7871 ± 0.0046 | 0.9945 ± 0.0010 | 0.2129 ± 0.0046 |
| D2 | C2 data, group split by `Src_IP` | 79 | 192,142 | 69,281 | 0.9861 ± 0.0006 | 0.8565 ± 0.0049 | 0.6480 ± 0.0090 | 0.9957 ± 0.0007 | 0.3520 ± 0.0090 |

Reading the table:
- Experiment A reproduces the recorded baseline exactly (difference 0.0).
- Removing duplicates before splitting leaves macro F1 unchanged (B); removing identifiers lowers it slightly (A_noid, C); deduplicating again after identifier removal lowers it to 0.9865 (C2).
- Group-aware splits (D1, D2) show the largest drops in macro F1 and Normal recall.
- **Caveat:** group splits also change the class composition of the training and test sets, so the drop cannot be attributed to leakage alone.
- D3 (chronological split) was skipped because a split lacks one class; see the audit above.

---

## 2. Multi-technology architecture

```mermaid
flowchart LR
    U([Browser]) -->|"HTTP :80 / :4200"| N
    subgraph NET["Docker bridge network iotid20-net"]
        N["frontend<br/>nginx + Angular 22"] -->|"/api/* proxy"| P
        P["backend-php<br/>PHP 8.3 + Slim 4 + Apache :8080"] -->|"HTTP JSON (internal)"| M
        M["ml-service<br/>Flask + scikit-learn :5000"]
        P --- DB[("SQLite<br/>volume php-data")]
        M --- MD[/"model_bundle.joblib<br/>read-only mount"/]
    end
```

| Tier | Technology | Responsibility |
|---|---|---|
| `frontend/` | Angular 22, nginx | Login, registration, prediction form (sample, CSV or manual input), history list and detail. nginx serves the build and proxies `/api/` to PHP, so the browser sees one origin. |
| `backend-php/` | PHP 8.3, Slim 4, SQLite (PDO), Composer | Accounts, bearer-token sessions, input validation, orchestration of the ML call, storage and retrieval of each user's prediction history, CORS. |
| `ml-service/` | Python 3.12, Flask, scikit-learn 1.9.1 | Loads the fitted pipeline and returns a class and probabilities. Reachable only on the internal Docker network. |

### How the tiers talk
1. The browser calls `/api/...` on the frontend container. Only the UI port is published to the internet.
2. nginx forwards to `backend-php:8080` on the Docker bridge network. The PHP API is also published on `127.0.0.1` only, for tests and `curl`.
3. For a prediction, PHP sends the feature object to `http://ml-service:5000/predict` (`ML_SERVICE_URL`), validates the answer, stores it for the logged-in user and returns it. A rejected input becomes `422`, an unavailable ML service `503`.
4. Authentication uses a random 64-hex bearer token. Only its SHA-256 hash is stored, with an expiry (`TOKEN_TTL_SECONDS`). Passwords use `password_hash` (bcrypt).
5. **CORS:** the PHP API answers preflights and adds `Access-Control-Allow-Origin` only for origins in `CORS_ALLOWED_ORIGINS`. Through the nginx proxy the UI is same-origin, but direct browser access to the API is also supported.

### PHP API
| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | no | Liveness |
| POST | `/auth/register` | no | Create account (email, password 8 to 72 characters) |
| POST | `/auth/login` | no | Returns a bearer token |
| GET | `/auth/me` | yes | Current user |
| POST | `/auth/logout` | yes | Revoke the token |
| GET | `/schema`, `/sample` | yes | Model input schema and a saved sample, from the ML service |
| POST | `/predictions` | yes | Submit the 83 features, store and return the result |
| GET | `/predictions?page=&per_page=` | yes | The user's history, newest first |
| GET | `/predictions/{id}` | yes | One record with its input (404 for other users' records) |

The ML service itself exposes `GET /health`, `/schema`, `/sample` and `POST /predict`.

### Machine-learning pipeline
Load CSV, separate the three target columns, split numeric and categorical features, impute (median or most frequent), scale, one-hot encode, `SelectKBest` ANOVA (up to 70 encoded features), `RandomForestClassifier(n_estimators=50, max_depth=15, min_samples_leaf=4, max_features="sqrt", random_state=42)`. Every fitted step lives in one scikit-learn `Pipeline`, so preprocessing statistics come from the training data only. The saved bundle also holds the feature names, input types, categories and class labels.

---

## 3. Local and Docker Compose guide

### Prerequisites
Docker Desktop (Compose v2), Git. For the non-Docker route also Python 3.12, Node.js 24, PHP 8.3 with Composer.

### A. Docker Compose (recommended)
```bash
git clone https://github.com/Huzaif072/iotid20-intrusion-detection.git
cd iotid20-intrusion-detection

# 1. Configuration: copy the template and edit if needed (the .env file is git-ignored)
cp .env.example .env

# 2. The trained model is not in Git. Create it once (needs the dataset, see below),
#    or point MODEL_DIR / SAMPLE_FILE in .env at an existing model folder.
python3.12 -m venv .venv && source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r ml-service/requirements.txt -r requirements-training.txt kagglehub
python scripts/download_dataset.py        # needs Kaggle credentials
python scripts/train_model.py             # writes ml-service/models/model_bundle.joblib and test_payload.json

# 3. Build and start everything with one command
docker compose up -d --build
docker compose ps                         # all three services should be (healthy)
```
Open **http://localhost:4200**, register, log in, **Load sample**, **Predict**, then open **History**. The PHP API is at `http://127.0.0.1:8080` (for example `/health`).

Stop with `docker compose down` (add `-v` to delete the SQLite database volume).

**Image tags.** `scripts/build_images.sh` builds `iotid20/ml-service`, `iotid20/backend-php` and `iotid20/frontend` as `v1.0.0` (or `IMAGE_TAG`) and also tags them `latest`.

**Without the dataset (CI-style stack).** To try the wiring with a tiny synthetic model, which makes no accuracy claim:
```bash
python scripts/make_ci_model.py /tmp/ci-model
MODEL_DIR=/tmp/ci-model SAMPLE_FILE=/tmp/ci-model/test_payload.json docker compose up -d --build
```

### Environment variables (`.env`, template in `.env.example`)
| Variable | Default | Meaning |
|---|---|---|
| `IMAGE_TAG` | `v1.0.0` | Version tag of the built images |
| `FRONTEND_PORT` | `4200` | Host port of the UI (use `80` on a server) |
| `BACKEND_PORT` / `BACKEND_BIND` | `8080` / `127.0.0.1` | Host port and address of the PHP API |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:4200` | Origins allowed to call the API from a browser |
| `TOKEN_TTL_SECONDS` | `86400` | Login token lifetime |
| `ML_TIMEOUT_SECONDS` | `10` | PHP timeout for the ML call |
| `MODEL_DIR`, `SAMPLE_FILE` | `./ml-service/models`, `./ml-service/test_payload.json` | Where the model files live (mounted read-only) |

Inside the containers the PHP service also reads `ML_SERVICE_URL` and `DB_PATH`, and the ML service reads `MODEL_PATH` and `SAMPLE_PATH`; `compose.yaml` sets them. Do not put secrets in Git.

### B. Run each tier locally (development)
Use three terminals, from the repository root.

```bash
# 1. ML service (needs the trained model files in ml-service/)
python ml-service/app.py                       # http://127.0.0.1:5000
```
```bash
# 2. PHP API (needs PHP 8.3 and Composer)
cd backend-php && composer install
ML_SERVICE_URL=http://127.0.0.1:5000 php -S 127.0.0.1:8080 -t public
```
```bash
# 3. Angular dev server; /api is proxied to 127.0.0.1:8080 by proxy.conf.json
cd frontend && npm ci && npm start             # http://localhost:4200
```

### Tests and checks
```bash
python -m pytest -q ml-service/tests dataset                 # ML service (mock model) and dataset checks
cd backend-php && composer install
vendor/bin/phpunit                                           # unit and feature tests
vendor/bin/phpstan analyse                                   # static analysis, level 8
find src public tests -name '*.php' -print0 | xargs -0 -n1 php -l
cd ../frontend && npm run lint && npm test && npx ng build --configuration production
# End-to-end (stack must be running): cd backend-php && vendor/bin/phpunit -c phpunit.e2e.xml
```
Without a local PHP install, run the PHP commands in a `php:8.3-cli` container.

### Docker evidence
> **TODO (author):** add a screenshot or paste of `docker compose ps` from your machine.

---

## 4. Decoupled and combined CI/CD evidence

Branching: `main`, `develop` and `feature/*`. Work happens on feature branches and flows through pull requests.

| Pipeline | File | Triggers on | What it does |
|---|---|---|---|
| 1. PHP backend | `.github/workflows/backend-ci.yml` | `backend-php/**` only | checkout, setup PHP 8.3, `composer install`, `php -l`, PHPStan, PHPUnit, archive build and JUnit artifacts |
| 2. Frontend | `.github/workflows/frontend-ci.yml` | `frontend/**` only | checkout, setup Node 24, `npm ci`, ESLint, unit tests (Vitest), production build, archive `dist` |
| 3. Integration gate | `.github/workflows/integration-e2e.yml` | pushes and pull requests to `main`/`develop` | build a synthetic CI model, `docker compose up -d --build --wait`, run the PHPUnit/curl E2E suite (10 tests), tear down |
| (extra) ML service | `.github/workflows/ml-service-ci.yml` | `ml-service/**`, `dataset/**` | pytest for the Flask service and the dataset checks |

**Failure isolation.** Each pipeline has its own path filter and its own result, so a failing PHP build does not start or mark the frontend pipeline. **Deployment gate.** The GitHub Pages deploy job `needs` the E2E job and runs only on pushes to `main`. On EC2, `deploy/deploy.sh` refuses to deploy a commit that has no successful `integration-e2e` run. See the [deployment guide](docs/AWS_EC2_DEPLOYMENT.md).

**What the gate does not prove.** CI cannot use the real model (trained on a 308 MB file kept out of Git), so Pipeline 3 uses a small synthetic model with the same bundle structure. It verifies the wiring (UI, PHP, ML service, database, CORS, auth), not detection quality.

### Evidence
Green runs of the pull request that introduced the pipelines (PR #2): [Backend CI](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/runs/51168452746), [Frontend CI](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/runs/51168452495), [Integration E2E](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/runs/51168452725), [ML Service and Dataset CI](https://github.com/Huzaif072/iotid20-intrusion-detection/actions/runs/51168452557). Live list: [Actions](https://github.com/Huzaif072/iotid20-intrusion-detection/actions).

| Workflow | Screenshot (green run on the merge commit `06f566b`, branch `develop`) |
|---|---|
| `backend-ci.yml` | ![Backend CI](docs/screenshots/backend-ci.png) |
| `frontend-ci.yml` | ![Frontend CI](docs/screenshots/frontend-ci.png) |
| `integration-e2e.yml` | ![Integration E2E](docs/screenshots/integration-e2e.png) |

See [`docs/screenshots/README.md`](docs/screenshots/README.md) for what each screenshot must show.

---

## 5. AWS EC2 and Ansible proof of work

### Deployment
The step-by-step guide, written to keep the exercise inside AWS credits, is [`docs/AWS_EC2_DEPLOYMENT.md`](docs/AWS_EC2_DEPLOYMENT.md). Server scripts are in [`deploy/`](deploy/).

**Planned configuration** (a plan, not a record of what was launched):

| Item | Plan |
|---|---|
| AMI / OS | Ubuntu Server 24.04 LTS |
| Instance type | `t3.small` (2 vCPU, 2 GiB) + 2 GB swap, 20 GiB gp3 disk |
| Public address | auto-assigned public IPv4 (no Elastic IP) |
| Security group | inbound **22/tcp from the author's IP only**, **80/tcp from anywhere**; nothing else (the PHP API listens on `127.0.0.1`, the ML service only on the Docker network) |
| Access | key pair, IMDSv2 required, no IAM role on the instance |

**Actual deployment (23 December 2026, local time; metrics taken 22 December 22:50 UTC).** One instance, `us-east-1a`, deployed from commit `bbef06e` with `deploy/deploy.sh`. The instance is temporary and is stopped or terminated after the evaluation, so the address below will not stay reachable.

| Item | Measured |
|---|---|
| Instance / OS | `t3.small`, Ubuntu 24.04.5 LTS, 2 vCPU, 1,905 MiB RAM + 2 GB swap, 20 GiB disk (19 GB root, 8.0 GB used) |
| Public address during the test | `http://3.218.142.30` (plain HTTP, no domain) |
| Deploy time | 1 min 45 s from `deploy.sh` start to three healthy containers (images built in 81 s) |
| Memory after deployment | instance 695 MiB used, 5 MiB swap; containers: frontend 34 MiB, PHP 60 MiB, ML service 156 MiB |
| Images | frontend 74.1 MB, ML service 685 MB, PHP 714 MB |
| `GET /api/health` latency | mean 6.2 ms, max 16.0 ms (20 requests) |
| `POST /api/predictions` latency (nginx, PHP, ML service, SQLite) | mean 461.1 ms, max 572.7 ms (20 requests) |
| Reachability from the internet | UI 200; unauthenticated API call 401; ports 8080 and 5000 do not answer |

Source of the measurements: the output of `deploy/collect_metrics.sh`, plus `curl` checks from outside the instance. One instance and 20 sequential requests only; this is not a load test.

| Evidence | Screenshot |
|---|---|
| Instance specifications | ![EC2 instance](docs/screenshots/ec2-instance.png) |
| Security group inbound rules (SSH source address hidden) | ![Security group](docs/screenshots/security-group.png) |
| Live application over the public address (account details hidden) | ![Live application](docs/screenshots/live-app.png) |
| `docker compose ps` on the instance | ![docker compose ps](docs/screenshots/ec2-compose-ps.png) |

### Ansible
[`ansible/inventory.ini`](ansible/inventory.ini) lists the three running containers and connects with `community.docker.docker`. [`ansible/install_monitoring.yml`](ansible/install_monitoring.yml) is idempotent and, in one run:
1. checks that every inventory container is running;
2. installs Python in a container only if it has none (the PHP and nginx images do not), because Ansible modules need it;
3. installs **htop** and **curl** (`apt` on Debian, `apk` on Alpine);
4. runs `htop --version` and `curl --version` in each container and fails if either breaks.

```bash
cd ansible
ansible-playbook install_monitoring.yml      # first run: changed > 0
ansible-playbook install_monitoring.yml      # second run: changed=0 on every container
```
The playbook changes the running containers, not the images; recreate a container and you must run it again. Details: [`ansible/README.md`](ansible/README.md).

| Evidence | Status |
|---|---|
| Playbook output on the EC2 instance, first run (`changed=2`, `2`, `1`) | ![Ansible run 1](docs/screenshots/ansible-run1.png) |
| Playbook output on the EC2 instance, second run (`changed=0` everywhere) | ![Ansible run 2](docs/screenshots/ansible-run2.png) |

---

## 6. Research manuscript and citation

| | |
|---|---|
| Working title | *Evaluating the Impact of Duplicate Records and Identifier-Based Features on IoTID20 Intrusion Detection Performance* |
| Target journal | *IET Networks* (Wiley) |
| Compiled PDF | [`paper/Journal_Manuscript.pdf`](paper/Journal_Manuscript.pdf) (draft v1, 11 pages) |
| LaTeX source | [`paper/`](paper/): `main.tex`, `refs.bib` (30 references), generated tables and figures, build instructions in [`paper/README.md`](paper/README.md) |
| Release | `v1.0.0` of this repository (no DOI; see `paper/README.md`) |
| Status | **Draft v1, not final.** It includes the required "System Architecture, DevOps Pipeline, and Reproducibility" part and passes the script checks in `paper/check_guide.py`. The EC2 deployment is recorded in it. Still pending: second-model review, the author's rewrite in their own words, verification of every reference against its source ([`paper/VERIFICATION.md`](paper/VERIFICATION.md)), and the evidence marked `TODO` (the paper still has one `TODO` marker: the AI-use disclosure). |

**Baseline paper to cite:**
> U. A. Zaki, M. U. Yaseen, M. Imran, and M. Kazim, "Attention-enhanced hybrid deep learning for intrusion detection in IoT networks," *IET Networks*, vol. 15, no. 1, p. e70037, 2026, doi: 10.1049/ntw2.70037.

**Dataset to cite:** I. Ullah and Q. H. Mahmoud, "A scheme for generating a dataset for anomalous activity detection in IoT networks," in *Advances in Artificial Intelligence, Canadian Conference on AI*, 2020, pp. 508 to 520. (Copied from the manuscript's bibliography. **TODO:** verify against the publisher.)

> **TODO (author):** finalise the AI-use disclosure the journal requires (the corresponding-author email is now filled in). Parts of this repository and the draft were produced with the help of an AI coding assistant (Claude Code), so the disclosure must be accurate.

---

## 7. Repository layout, testing and limitations

```text
backend-php/     PHP API: src/, public/, tests/ (unit, feature, E2E), Dockerfile, composer.json, phpstan.neon
ml-service/      Flask inference service: app.py, tests/, Dockerfile (models/ and test_payload.json are git-ignored)
frontend/        Angular app: src/, ESLint config, Vitest specs, nginx.conf, Dockerfile
dataset/         5,000-row sample, DATA_DICTIONARY.md, preprocess.py, tests
ansible/         inventory.ini, install_monitoring.yml, ansible.cfg
deploy/          EC2 bootstrap, model push, gated deploy and metrics scripts
scripts/         download_dataset.py, train_model.py, leakage_experiments.py, time_diagnostic.py, make_ci_model.py, build_images.sh
results/leakage/ Outputs of the leakage experiments (do not edit)
docs/            Deployment guide, research notes, screenshots checklist
paper/           Manuscript draft (LaTeX, generated tables, compiled PDF, verification notes)
notebooks/       Exploratory reproduction notebook (paper-inspired, not a faithful reproduction)
.github/workflows/  backend-ci, frontend-ci, ml-service-ci, integration-e2e
compose.yaml, .env.example
```

### Automated tests (counts from the latest local runs)
| Suite | Tests |
|---|---:|
| PHPUnit (unit and feature) | 31 |
| PHPUnit end-to-end (against the Compose stack) | 10 |
| ML service (pytest, mock model) | 9 |
| Dataset checks (pytest) | 8 |
| Angular (Vitest) | 5 |

### Limitations
- The deployed model is a Random Forest baseline, **not** the paper's CNN-GRU-attention model, and no result here reproduces the paper.
- Reported accuracies come from record-level splits that may be optimistic; the leakage experiments quantify this for IoTID20 only. Group-split results also change class composition.
- The 5,000-row sample is balanced and de-duplicated. It demonstrates the pipeline and must not be used to compare accuracy.
- CI uses a synthetic model. Passing CI shows the system is wired correctly, not that it detects intrusions.
- The EC2 deployment serves plain HTTP with open registration. Use throwaway passwords, and stop the instance when it is not being demonstrated.
- The GitHub Pages site is a static demonstration of the interface only: https://huzaif072.github.io/iotid20-intrusion-detection/
- Joblib model files can execute code when loaded. Only load bundles you created.

### Disclaimer
Research and teaching prototype. It is not a production intrusion-detection or intrusion-prevention system, and benchmark accuracy on IoTID20 does not establish effectiveness against real attacks.
