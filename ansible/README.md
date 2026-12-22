# Ansible: monitoring tools in every running container

`install_monitoring.yml` installs and verifies **htop** and **curl** in all three application containers (`ml-service`, `backend-php`, `frontend`) in one run, using the `community.docker.docker` connection plugin (`docker exec` under the hood).

## Prerequisites on the control node
- Docker CLI with access to the Docker daemon (on EC2: your user in the `docker` group)
- The stack running: `docker compose up -d --build` from the repository root
- Ansible: `python3 -m venv ~/.venv-ansible && ~/.venv-ansible/bin/pip install ansible` (the full package already includes the collections). With only `ansible-core`, run `ansible-galaxy collection install -r requirements.yml`.

## Run
```bash
cd ansible
ansible-playbook install_monitoring.yml      # first run: installs, "changed" > 0
ansible-playbook install_monitoring.yml      # second run: every host shows changed=0 (idempotent)
```
Inventory names are the Compose defaults (`iotid20-<service>-1`). If `docker compose ps` shows other names, edit `inventory.ini`.

## What it does
1. **Pre-flight** (control node): fails with a clear message if any inventory container is not running.
2. **Bootstrap**: Ansible modules need Python inside the container. The PHP (Debian) and nginx (Alpine) images have none, so Python is installed only when `python3` is missing (`raw` task, idempotent by test).
3. **Install**: `apt` on Debian/Ubuntu images, `community.general.apk` on Alpine images.
4. **Verify**: runs `htop --version` and `curl --version` in each container and fails the play if either does not work, then prints the versions.

## Limits
- This changes the **running containers**, not the images. After `docker compose up --force-recreate` (or a rebuild) the tools are gone; run the playbook again. Baking them into the Dockerfiles would be the permanent fix but is not what the brief asks for.
- Python is added to the PHP and frontend containers only so Ansible can work.
