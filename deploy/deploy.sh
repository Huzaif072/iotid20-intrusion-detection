#!/usr/bin/env bash
# Run ON THE SERVER from the repository root:  ./deploy/deploy.sh
#
# 1. Gate: refuses to deploy a commit unless its integration-e2e workflow run succeeded
#    on GitHub (set FORCE=1 to override, e.g. for a first manual test).
# 2. Creates .env from deploy/env.ec2.example on first run (public IP read from instance metadata).
# 3. Checks the model files are present, then runs docker compose up -d --build --wait.
set -euo pipefail

cd "$(dirname "$0")/.."
MODEL_DIR_DEFAULT="$HOME/iotid20-model"

# Reads GitHub's workflow-runs JSON on stdin and prints its total_count.
successful_runs() {
  sed -n 's/.*"total_count"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1
}

repo_slug() {
  git remote get-url origin | sed -E 's#^(https://github.com/|git@github.com:)##; s#\.git$##'
}

gate() {
  local sha slug json count
  sha="$(git rev-parse HEAD)"
  slug="$(repo_slug)"
  echo ">> Gate: looking for a successful integration-e2e run for ${sha:0:10} ($slug)"
  if ! json="$(curl -fsS -m 15 "https://api.github.com/repos/$slug/actions/workflows/integration-e2e.yml/runs?head_sha=$sha&status=success&per_page=1")"; then
    echo "!! Could not query GitHub (private repo, rate limit or no network). Refusing to deploy. FORCE=1 overrides." >&2
    return 1
  fi
  count="$(printf '%s' "$json" | successful_runs)"
  if [ "${count:-0}" -ge 1 ]; then
    echo ">> Gate passed: the E2E pipeline succeeded for this commit."
  else
    echo "!! No successful integration-e2e run for this commit. Push it and wait for the green check, or use FORCE=1." >&2
    return 1
  fi
}

if [ "${1:-}" = "--self-test-parse" ]; then successful_runs; exit 0; fi   # used by tests

if [ "${FORCE:-0}" = "1" ]; then
  echo "!! FORCE=1: skipping the E2E gate"
else
  gate
fi

if [ ! -f .env ]; then
  echo ">> Creating .env from deploy/env.ec2.example"
  token="$(curl -fsS -m 3 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' || true)"
  ip="$(curl -fsS -m 3 -H "X-aws-ec2-metadata-token: $token" http://169.254.169.254/latest/meta-data/public-ipv4 || true)"
  [ -n "$ip" ] || { echo "!! Could not read the public IP from instance metadata. Copy deploy/env.ec2.example to .env and edit it." >&2; exit 1; }
  sed "s#__PUBLIC_IP__#$ip#g; s#__MODEL_DIR__#$MODEL_DIR_DEFAULT#g" deploy/env.ec2.example > .env
  chmod 600 .env
fi

model_dir="$(sed -n 's/^MODEL_DIR=//p' .env | tail -n 1)"
sample="$(sed -n 's/^SAMPLE_FILE=//p' .env | tail -n 1)"
for f in "$model_dir/model_bundle.joblib" "$sample"; do
  [ -f "$f" ] || { echo "!! Missing $f. Run deploy/push_model.sh from your computer first." >&2; exit 1; }
done

echo ">> Building and starting the stack"
docker compose up -d --build --wait --wait-timeout 600
docker compose ps

port="$(sed -n 's/^FRONTEND_PORT=//p' .env | tail -n 1)"
curl -fsS "http://127.0.0.1:${port:-80}/api/health" && echo
echo ">> Deployed. Open http://$(sed -n 's#^CORS_ALLOWED_ORIGINS=http://##p' .env | tail -n 1)"
