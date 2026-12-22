# Deploying to AWS EC2 (credit-safe, least privilege)

This guide deploys the full stack (nginx UI, PHP API, Flask ML service) on **one** Ubuntu EC2 instance with Docker Compose. It is written so the whole exercise stays inside AWS credits and is switched off afterwards.

> Everything marked **[you]** can only be done by you in the AWS console or on your computer. Never paste the `.pem` key, root password, MFA codes or access keys into chat, issues or Git.

## 0. Cost rules (read first)

| Item | Rate (us-east-1, on-demand) | Source |
|---|---|---|
| `t3.small` instance (2 vCPU, 2 GiB) | about **$0.0208 / hour** | third-party price trackers; confirm in your region on the [EC2 pricing page](https://aws.amazon.com/ec2/pricing/on-demand/) |
| Public IPv4 address | **$0.005 / hour** per address, even when idle | [AWS public IPv4 pricing](https://aws.amazon.com/vpc/pricing/) |
| EBS gp3 disk | about **$0.08 / GB-month** (20 GB is about $1.60) | from memory; confirm on the [EBS pricing page](https://aws.amazon.com/ebs/pricing/) |

Worked estimates with those rates (prices differ a little per region):

| Usage | Instance + IPv4 | Disk | Total |
|---|---:|---:|---:|
| 7 days, left on | 168 h x $0.0258 = $4.33 | about $0.40 | **about $4.7** |
| 30 days, left on | 720 h x $0.0258 = $18.58 | $1.60 | **about $20** |
| Stopped (instance off) | $0 compute | disk still billed | **about $1.60 / month** |

With $99.97 of credits this is comfortably covered **if you switch it off afterwards**. Rules:

1. Use **one** `t3.small`, **one** 20 GiB disk, **no Elastic IP** (an unattached one bills), **no load balancer, NAT gateway, RDS or other services**.
2. **Stop** the instance whenever you are not demoing. **Terminate** it (and delete the volume) once marking is finished. See section 11.
3. Check **Billing and Cost Management > Credits**: the balance, the expiry date, and which services the credits apply to. EC2 and EBS normally qualify; Marketplace software normally does not. Credits that run out or expire turn into real charges on your card because you are on the paid plan.
4. Check **Billing > Bills / Cost Explorer** the day after launching and again before you stop working. Costs appear with a delay of hours.

### Before you launch **[you]**
- Root user has **MFA** enabled.
- **Billing > Budgets > Create budget**: use the "Zero spend budget" template with your email. AWS cannot always tell you whether it counts spend before or after credits, so do not rely on it alone; the Credits page is the source of truth.
- Pick **one region** and use it for everything. Resources in another region are invisible in the console.

## 1. Create an SSH key pair **[you]**
EC2 > **Key pairs** > **Create key pair**: name `iotid20-key`, type RSA, format `.pem`. The browser downloads the private key **once**.

```bash
mkdir -p ~/.ssh && mv ~/Downloads/iotid20-key.pem ~/.ssh/ && chmod 400 ~/.ssh/iotid20-key.pem
```
Never commit it (`*.pem` is git-ignored here).

## 2. Create the security group **[you]**
EC2 > **Security groups** > **Create security group**, name `iotid20-web`, default VPC.

| Type | Port | Source | Why |
|---|---|---|---|
| SSH | 22 | **My IP** (the console fills it in) | administration only from your connection |
| HTTP | 80 | Anywhere-IPv4 `0.0.0.0/0` | the public web UI |

Leave **outbound** at the default. Do **not** open 8080 (PHP API), 5000 (ML service) or 4200: the UI container proxies `/api` internally and the compose file binds the API to `127.0.0.1`.

Notes:
- **443 is not opened.** There is no domain or certificate, so there is no HTTPS service to expose. Opening a port with nothing behind it only adds exposure.
- If your home IP changes, SSH stops working. Edit the SSH rule and choose My IP again.

## 3. Launch the instance **[you]**
EC2 > **Launch instance**:

| Setting | Value |
|---|---|
| Name | `iotid20-demo` |
| AMI | **Ubuntu Server 24.04 LTS**, 64-bit (x86) |
| Instance type | **t3.small** |
| Key pair | `iotid20-key` |
| Network > Security group | select existing `iotid20-web` |
| Auto-assign public IP | **Enable** (a normal auto-assigned public IP; do not allocate an Elastic IP) |
| Storage | **20 GiB gp3** |
| Advanced > Metadata version | **V2 only** (IMDSv2 required) |
| IAM instance profile | none (the instance needs no AWS permissions) |

Why `t3.small`: the running stack uses about 485 MiB (measured locally: frontend 45, PHP 125, ML 314 MiB), but building the images on the server (`npm ci`, Angular build, `pip install`) peaks higher. 2 GiB plus the 2 GB swap file from the bootstrap script gives headroom. A 1 GiB `t3.micro` would be cheaper but is a gamble during the build.

Launch, then copy the **Public IPv4 address** from the instance page.

## 4. Connect and bootstrap the server

```bash
ssh -i ~/.ssh/iotid20-key.pem ubuntu@<EC2_PUBLIC_IP>
```
On the server:
```bash
git clone https://github.com/Huzaif072/iotid20-intrusion-detection.git
cd iotid20-intrusion-detection
git checkout main            # or the branch you are deploying
sudo ./deploy/ec2-bootstrap.sh
exit                         # log out and back in so the docker group applies
```
`ec2-bootstrap.sh` installs Docker Engine and the Compose plugin from Docker's official apt repository, `git`, `python3-venv`, and creates a 2 GB swap file. It is safe to run again.

## 5. Copy the model from your computer **[you]**
The trained model is git-ignored (too large to retrain in CI, and it is a research artifact), so it travels separately. From the repository root on your computer:

```bash
./deploy/push_model.sh ~/.ssh/iotid20-key.pem ubuntu@<EC2_PUBLIC_IP>
```
It copies `model_bundle.joblib` and `test_payload.json` to `~/iotid20-model/` on the server and prints the SHA-256 of both sides. **They must match.**

## 6. Deploy
Back on the server (`ssh` in again), in the repository folder:

```bash
./deploy/deploy.sh
```
What it does:
1. **Gate.** It asks GitHub whether the `integration-e2e` workflow succeeded for exactly this commit and refuses otherwise. This is the "deployment blocked if E2E fails" rule for the EC2 path. `FORCE=1 ./deploy/deploy.sh` overrides it; use that only for a first manual test and say so in your report.
2. Creates `.env` from `deploy/env.ec2.example` (public IP read from instance metadata, UI on port 80, API on loopback).
3. Checks the model files exist, then runs `docker compose up -d --build --wait`.
4. Prints `docker compose ps` and calls `/api/health`.

The first build takes several minutes. If `npm ci` fails with a network error, run the script again.

## 7. Verify publicly **[you]**
1. In your browser open `http://<EC2_PUBLIC_IP>` (plain `http`).
2. Register with a **throwaway password** (see section 10), log in, run **Load sample > Predict**, open **History** and a detail page.
3. From your computer: `curl http://<EC2_PUBLIC_IP>/api/health` returns `{"status":"ok"}`.
4. Confirm the private ports are closed: `curl -m 5 http://<EC2_PUBLIC_IP>:8080/health` should time out.

## 8. Ansible on the instance
The server is the control node; the containers are the targets.

```bash
python3 -m venv ~/.venv-ansible && ~/.venv-ansible/bin/pip install ansible
docker compose ps                       # confirm names iotid20-ml-service-1, iotid20-backend-php-1, iotid20-frontend-1
cd ansible
~/.venv-ansible/bin/ansible-playbook install_monitoring.yml    # run 1: changed > 0
~/.venv-ansible/bin/ansible-playbook install_monitoring.yml    # run 2: changed=0
```
Do not recreate containers between the two runs. Details are in `ansible/README.md`.

## 9. Collect real metrics for the README and paper
```bash
cd ~/iotid20-intrusion-detection && ./deploy/collect_metrics.sh | tee ~/metrics.txt
```
It prints instance type, region, OS, memory, disk, container memory, image sizes, and the mean/max latency of 20 health calls and 20 predictions. Locally on a laptop a prediction took about 0.47 s, almost all of it model inference in the ML service (about 3 ms for a call that does no inference). Report what **your** instance prints, not these numbers.

Fill this table from the real output only:

| Metric | Value |
|---|---|
| Instance type / region / AMI | |
| vCPU / RAM / disk | |
| Image build time on the instance (`time docker compose build`) | |
| Memory in use, three containers (`docker stats`) | |
| `GET /api/health` mean latency | |
| `POST /api/predictions` mean latency | |
| Deploy-to-healthy time | |

## 10. Security notes (state these honestly in the report)
- **The site is plain HTTP.** Passwords and tokens cross the internet unencrypted. Use a throwaway password you use nowhere else. A real deployment needs a domain and a TLS certificate (for example Let's Encrypt behind a reverse proxy).
- **Registration is open.** Anyone who finds the IP can create an account and call the model. Stop the instance when you are not demoing.
- SSH is restricted to your IP and key-only; the instance has no IAM role and holds no AWS credentials.
- Only the UI port (80) is public. The PHP API listens on `127.0.0.1` and the ML service on the internal Docker network.
- The app is a research/teaching prototype, not a deployed security control.

## 11. Evidence to capture **[you]** (README section 5)
1. EC2 instance details: type, AMI, region/AZ, public IPv4.
2. Security group **inbound rules** (only 22 from your IP, 80 from anywhere).
3. Browser on `http://<EC2_PUBLIC_IP>` showing a prediction and the history list (address bar visible).
4. `docker compose ps` on the server.
5. Ansible run 1 and run 2 recaps.
6. `metrics.txt` output.
7. Billing > Credits page after the exercise (shows what was used).

## 12. Switch it off
| Goal | Action | Result |
|---|---|---|
| Pause between demos | EC2 > Instances > **Instance state > Stop** | no compute charge; disk still billed; **the public IP changes on start** |
| Finished | **Terminate instance**; then EC2 > **Volumes**: confirm none remain | compute and disk charges stop |

After restarting a stopped instance: get the new IP, then on the server `cd ~/iotid20-intrusion-detection`, edit `.env` (`CORS_ALLOWED_ORIGINS=http://<NEW_IP>`), run `docker compose up -d`, and re-run the Ansible playbook (container restarts keep the tools, but recreated containers lose them).

End-of-exercise checklist: no running instances, no volumes, no Elastic IPs, no extra key pairs you care about, Billing shows the expected small amount against credits.

## Troubleshooting
| Symptom | Likely cause and fix |
|---|---|
| `ssh` times out | SSH rule's source is an old IP: edit it to My IP. Instance still starting. Wrong IP after a stop/start |
| `Permission denied (publickey)` | wrong key, user must be `ubuntu`, run `chmod 400` on the key |
| `permission denied ... docker.sock` | log out and back in after bootstrap |
| Build killed or `npm ci` exits 137 | out of memory: confirm swap with `free -m`, run `./deploy/deploy.sh` again |
| Gate says no successful run | push the commit, wait for the green check on GitHub Actions, or `FORCE=1` for a one-off test |
| Gate says it could not query GitHub | private repo, rate limit or no network; make the repo public or use `FORCE=1` |
| UI loads but login fails | `docker compose logs backend-php ml-service`; check the model files exist at `MODEL_DIR` |
| `/health` of ml-service unhealthy | model file missing or scikit-learn version mismatch; check `docker compose logs ml-service` |
