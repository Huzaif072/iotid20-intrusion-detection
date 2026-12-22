#!/usr/bin/env bash
# Run on the server after deployment. Prints real measurements for the paper's
# "AWS EC2 deployment metrics" and the README. Nothing is estimated.
set -euo pipefail
cd "$(dirname "$0")/.."
PORT="$(sed -n 's/^FRONTEND_PORT=//p' .env | tail -n 1)"; PORT="${PORT:-80}"
BASE="http://127.0.0.1:$PORT/api"

echo "== Date (UTC): $(date -u +%FT%TZ)"
token="$(curl -fsS -m 3 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' 2>/dev/null || true)"
if [ -n "$token" ]; then
  for k in instance-type placement/region public-ipv4; do
    echo "== $k: $(curl -fsS -m 3 -H "X-aws-ec2-metadata-token: $token" "http://169.254.169.254/latest/meta-data/$k")"
  done
fi
# Linux-only tools are optional so the rest still runs on other systems.
os_name="unknown"
if [ -r /etc/os-release ]; then
  # shellcheck disable=SC1091
  os_name="$(. /etc/os-release && echo "$PRETTY_NAME")"
fi
echo "== OS: $os_name | CPUs: $(nproc 2>/dev/null || echo n/a)"
echo "== Memory (MiB)"; { free -m 2>/dev/null || echo "free not available"; }
echo "== Disk"; df -h /
echo "== Containers"; docker compose ps
echo "== Container memory/CPU"; docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.CPUPerc}}'
echo "== Images"; docker images --filter "reference=iotid20/*" --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'

avg_ms() { awk '{s+=$1; if($1>m)m=$1; n++} END {printf "mean %.1f ms, max %.1f ms over %d requests\n", s/n*1000, m*1000, n}'; }
echo "== GET /api/health latency (20 requests)"
for _ in $(seq 20); do curl -s -o /dev/null -w '%{time_total}\n' "$BASE/health"; done | avg_ms

email="metrics-$(date +%s)@example.com"; pw="metrics-$(date +%s)-pw"
curl -fsS -X POST "$BASE/auth/register" -H 'Content-Type: application/json' -d "{\"email\":\"$email\",\"password\":\"$pw\"}" >/dev/null
tok="$(curl -fsS -X POST "$BASE/auth/login" -H 'Content-Type: application/json' -d "{\"email\":\"$email\",\"password\":\"$pw\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')"
sample="$(mktemp)"; trap 'rm -f "$sample"' EXIT
curl -fsS -H "Authorization: Bearer $tok" "$BASE/sample" > "$sample"
echo "== POST /api/predictions latency (20 requests, UI -> PHP -> ML -> SQLite)"
for _ in $(seq 20); do
  curl -s -o /dev/null -w '%{time_total}\n' -X POST "$BASE/predictions" -H "Authorization: Bearer $tok" -H 'Content-Type: application/json' -d @"$sample"
done | avg_ms
