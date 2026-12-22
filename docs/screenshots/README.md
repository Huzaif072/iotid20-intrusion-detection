# Screenshots

The README links to these files. They are **real screenshots taken by the author**. Status on 23 December 2026: `ec2-instance`, `security-group`, `live-app`, `ec2-compose-ps`, `ansible-run1` and `ansible-run2` are present (account name and ID, browser tabs, profile email and the SSH source address were blacked out before publishing). `backend-ci`, `frontend-ci` and `integration-e2e` are present too (profile email and tab titles blacked out). Nothing is missing.
Save each one here with the exact name, then replace the matching `**TODO**` cell in the root `README.md`
with `![description](docs/screenshots/<name>.png)`.

| File | Must show |
|---|---|
| `backend-ci.png` | GitHub Actions page of **Backend CI (PHP)** with a green check, the commit, the branch and all steps passed |
| `frontend-ci.png` | **Frontend CI (Angular)**: green, steps `npm ci`, lint, tests, build visible |
| `integration-e2e.png` | **Integration E2E**: green, including the Compose start-up and the end-to-end test step |
| `ec2-instance.png` | EC2 console, instance details: instance type, AMI, region/zone, public IPv4, state running |
| `security-group.png` | Security group **Inbound rules**: only 22 (your IP) and 80 |
| `live-app.png` | Browser on `http://<EC2_PUBLIC_IP>` with the address bar visible, showing a prediction and/or history |
| `ec2-compose-ps.png` | `docker compose ps` on the instance, three services healthy |
| `ansible-run1.png` | Ansible first run, full recap with `changed` greater than 0 |
| `ansible-run2.png` | Ansible second run, recap with `changed=0` on every container |
| `docker-compose-ps-local.png` (optional) | `docker compose ps` on your computer |

Before capturing: hide anything private (email addresses you do not want public, account IDs, the key file name path is fine, never show the key contents), and do not show AWS billing or credit amounts unless you intend to publish them.
