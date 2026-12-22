#!/usr/bin/env bash
# One-time server setup for a fresh Ubuntu 24.04 EC2 instance: Docker Engine + Compose plugin,
# git, python3-venv (for Ansible) and a 2 GB swap file (the image build is the memory peak).
# Idempotent: safe to run again.   Usage:  sudo ./deploy/ec2-bootstrap.sh
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "Run with sudo: sudo $0" >&2; exit 1; }
TARGET_USER="${SUDO_USER:-ubuntu}"
export DEBIAN_FRONTEND=noninteractive

echo ">> Installing base packages"
apt-get update -qq
apt-get install -y -qq ca-certificates curl git python3-venv

echo ">> Adding Docker's official apt repository"
install -m 0755 -d /etc/apt/keyrings
if [ ! -s /etc/apt/keyrings/docker.asc ]; then
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
fi
# shellcheck disable=SC1091
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${UBUNTU_CODENAME:-$VERSION_CODENAME} stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -qq
apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

if [ "${BOOTSTRAP_SKIP_SERVICES:-0}" != "1" ]; then
  systemctl enable --now docker
  usermod -aG docker "$TARGET_USER"
  echo ">> $TARGET_USER added to the docker group (log out and back in for it to apply)"
fi

if [ "${BOOTSTRAP_SKIP_SWAP:-0}" != "1" ]; then
  active_swap="$(swapon --show=NAME --noheadings || true)"
  if grep -qx '/swapfile' <<<"$active_swap"; then
    echo ">> Swap already active"
  else
    echo ">> Creating 2 GB swap file"
    [ -f /swapfile ] || { fallocate -l 2G /swapfile; chmod 600 /swapfile; mkswap /swapfile >/dev/null; }
    swapon /swapfile
    grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  fi
fi

echo ">> Done"
docker --version
docker compose version
