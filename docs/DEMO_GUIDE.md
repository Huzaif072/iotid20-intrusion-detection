# Demo guide

## 15 minutes before
1. Start **Docker Desktop** and wait until it says the engine is running.
2. In a terminal: `cd /Users/shoaibamir/Documents/iotid20-intrusion-detection`
3. `docker compose up -d` (no `--build`: the images already exist, so no internet is needed), then `docker compose ps`. All three services must say **healthy** (about 20 s).
4. Open **http://localhost:4200**, register `demo@example.com` with a demo password, log in, **Load sample**, **Predict**, check **History**. Leave that tab open.
5. Optional clean slate (deletes old test users): `docker compose down -v && docker compose up -d`.
6. Open backup tabs: the GitHub **Actions** page, the repository README, `report/Project_Report.pdf`, `paper/Journal_Manuscript.pdf`.

## Suggested order (about 10 minutes)
| Min | Show | Say |
|---:|---|---|
| 1 | Report, architecture figure | Three tiers on one Docker network; only the web port is public |
| 1 | GitHub README, folder layout | Monorepo, `main`/`develop`/`feature/*`, release v1.0.0 |
| 1.5 | Actions page | Separate backend and frontend pipelines with path filters; the combined E2E pipeline gates deployment |
| 1.5 | Terminal: `docker compose ps`, `docker images | grep iotid20`, `cat .env.example` | One command starts everything; versioned tags; config from `.env` |
| 2 | Browser: register, login, Load sample, Predict, History, Details, Log out | PHP handles users and history; Flask serves the model |
| 1 | Terminal: `curl -s -o /dev/null -w "%{http_code}\n" localhost:4200/api/predictions` | 401 without a token: the API is protected |
| 1.5 | Report: EC2 screenshots, security group, Ansible runs | Deployed on EC2; ports 22 (my IP) and 80 only; Ansible second run `changed=0` |
| 1 | Report: results table | Conventional split 0.9945 macro F1; group splits lower, but they also change class composition, so this is not proof of leakage alone |

## Live Ansible demo (optional, 1 minute)
The containers were just recreated, so the tools are missing and the first run changes things.
```bash
cd ansible && export PYTHONWARNINGS=ignore
~/.venv-ansible/bin/ansible-playbook install_monitoring.yml   # changed > 0
~/.venv-ansible/bin/ansible-playbook install_monitoring.yml   # changed=0
```
Do not run `docker compose up --force-recreate` between the two runs.

## Questions to expect
- **Why a Random Forest, not the paper's CNN-GRU?** The research question is about the evaluation (duplicates, identifiers, splits), and a fast repeatable baseline lets every difference be traced to the data and the split. The base paper's model is not reproduced.
- **Why does CI use a synthetic model?** The real model comes from a 308 MB file kept out of Git. CI proves the wiring between tiers, not accuracy.
- **Why SQLite, and tokens instead of cookie sessions?** One container fewer and less memory on a small instance; bearer tokens avoid cookie and CORS complications. Tokens are stored hashed, with expiry.
- **Why no automatic deploy from GitHub Actions?** The runners' address ranges are huge, so SSH would have to be open to everyone. The server script checks that the commit passed the E2E pipeline instead.
- **What does idempotent mean?** Running the playbook again changes nothing (`changed=0`).
- **Is leakage proven?** No. Duplicates had no visible effect on macro F1; group splits lowered it but also changed class composition.
- **What are the limits?** One instance, plain HTTP, 20-request latency test, chronological split impossible, draft manuscript.

## If something goes wrong
| Problem | Fix |
|---|---|
| `Cannot connect to the Docker daemon` | Docker Desktop is not running: open it and wait |
| Port 4200 busy | `lsof -i :4200` to see what uses it, or set `FRONTEND_PORT=4300` in `.env` and use that port |
| A service is `unhealthy` | `docker compose logs ml-service` (usually the model files are missing from `ml-service/models/`) |
| Login or page looks odd | Open a private window, or `docker compose restart` |
| Start over | `docker compose down && docker compose up -d` |

## Backup: the AWS instance
The instance is stopped. If you want to show it live: EC2 console, region N. Virginia, select `iotid20-demo`, **Instance state, Start**. Wait about 2 minutes for 3/3 checks, copy the **new** public IPv4 address, and open `http://<that address>`. The containers restart on their own. Stop the instance again afterwards. It is plain HTTP, so use a throwaway password.
